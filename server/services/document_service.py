
import logging
import math
import uuid
from pathlib import Path

from fastapi import UploadFile
from llama_index.core.base.embeddings.base import BaseEmbedding
from sqlalchemy.orm import Session

from ai_engine.ingestion.indexer import load_index
from ai_engine.pipeline import ingest_document

from server.core.config import settings
from server.core.exceptions import (
    ApplicationValidationError,
    DocumentProcessingError,
    ResourceConflictError,
    ResourceNotFoundError,
)
from server.database.repositories.document_repository import (
    DocumentRepository,
)
from server.models.category import Category
from server.models.document import Document
from server.schemas.document import (
    DocumentCreate,
    DocumentListResponse,
    DocumentUpdate,
)


logger = logging.getLogger(__name__)


REJECTION_CATEGORIES = {
    "confidential_info",
    "inaccurate_or_outdated",
    "not_relevant",
    "incomplete_or_unreadable",
    "other",
}


class DocumentService:

    def __init__(
        self,
        db: Session,
        embed_model: BaseEmbedding | None = None,
    ):
        self.db = db
        self.embed_model = embed_model
        self.repository = DocumentRepository(db)

    # ---------------------------------------------------------
    # CATEGORY AND FILE VALIDATION
    # ---------------------------------------------------------

    def _get_category(self, category_id: int) -> Category:

        category = self.db.get(Category, category_id)

        if category is None or not category.is_active:
            raise ResourceNotFoundError(
                "The selected document category does not exist."
            )

        return category

    def _validate_upload(
        self,
        file: UploadFile,
    ) -> tuple[str, str, bytes]:

        if not file.filename:
            raise ApplicationValidationError(
                "A filename is required."
            )

        original_filename = file.filename.replace("\\", "/").rsplit(
            "/", 1
        )[-1]

        if not original_filename:
            raise ApplicationValidationError(
                "Invalid filename."
            )

        if len(original_filename) > 255:
            raise ApplicationValidationError(
                "Filename is too long."
            )

        extension = Path(original_filename).suffix.lower()

        if extension not in settings.ALLOWED_FILE_EXTENSIONS:
            raise ApplicationValidationError(
                "Only PDF and TXT documents are supported."
            )

        max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

        try:
            contents = file.file.read(max_size + 1)
            file.file.seek(0)

        except Exception as error:
            raise ApplicationValidationError(
                "Unable to read the uploaded file."
            ) from error

        if not contents:
            raise ApplicationValidationError(
                "The uploaded file is empty."
            )

        if len(contents) > max_size:
            raise ApplicationValidationError(
                f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB} MB limit."
            )

        if extension == ".pdf" and not contents.startswith(b"%PDF-"):
            raise ApplicationValidationError(
                "The uploaded file is not a valid PDF."
            )

        if extension == ".txt":
            try:
                contents.decode("utf-8-sig")

            except UnicodeDecodeError as error:
                raise ApplicationValidationError(
                    "Text files must use UTF-8 encoding."
                ) from error

        return original_filename, extension, contents

    # ---------------------------------------------------------
    # VECTOR INDEX MANAGEMENT
    # ---------------------------------------------------------

    def _remove_from_vector_index(
        self,
        document_id: int,
    ) -> None:

        index_dir = Path(settings.VECTOR_STORE_DIR)

        if not index_dir.exists() or not any(index_dir.iterdir()):
            return

        index = load_index(
            embed_model=self.embed_model,
            persist_dir=index_dir,
        )

        ref_doc_info = index.docstore.get_all_ref_doc_info()

        document_id_string = str(document_id)
        document_prefix = f"{document_id}:page:"

        matching_ids = [
            ref_doc_id
            for ref_doc_id in ref_doc_info
            if (
                ref_doc_id == document_id_string
                or ref_doc_id.startswith(document_prefix)
            )
        ]

        for ref_doc_id in matching_ids:
            index.delete_ref_doc(
                ref_doc_id,
                delete_from_docstore=True,
            )

        if matching_ids:
            index.storage_context.persist(
                persist_dir=str(index_dir)
            )

    def _ingest_document(
        self,
        document: Document,
        review_status: str,
    ) -> None:

        category = self._get_category(document.category_id)

        metadata = {
            "document_id": str(document.id),
            "category": category.name,
            "review_status": review_status,
        }

        ingest_document(
            file_path=document.file_path,
            embed_model=self.embed_model,
            metadata=metadata,
            persist_dir=settings.VECTOR_STORE_DIR,
        )

    # ---------------------------------------------------------
    # DOCUMENT UPLOAD
    # ---------------------------------------------------------

    def upload_document(
        self,
        file: UploadFile,
        document_data: DocumentCreate,
        admin_id: int,
    ) -> Document:

        category = self._get_category(document_data.category_id)

        original_filename, extension, contents = (
            self._validate_upload(file)
        )

        title = document_data.title.strip()

        if len(title) < 2:
            raise ApplicationValidationError(
                "Document title must contain at least two characters."
            )

        stored_filename = f"{uuid.uuid4().hex}{extension}"

        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)

        file_path = upload_dir / stored_filename

        try:
            file_path.write_bytes(contents)

            document = self.repository.create(
                title=title,
                original_filename=original_filename,
                stored_filename=stored_filename,
                file_path=str(file_path),
                file_type=extension.lstrip("."),
                file_size=len(contents),
                category_id=category.id,
                admin_id=admin_id,
                review_status="pending",
                rejection_category=None,
                rejection_reason=None,
                processing_status="pending",
            )

            self.db.commit()
            self.db.refresh(document)

        except Exception:
            self.db.rollback()

            if file_path.exists():
                file_path.unlink(missing_ok=True)

            raise

        try:
            self.process_document(document.id)

        except DocumentProcessingError:
            document = self.get_document(document.id)

        return document


    def replace_document_file(
        self,
        document_id: int,
        file: UploadFile,
    ) -> Document:
        """Replace a document's file while preserving its record identity."""

        document = self.get_document(document_id)

        original_filename, extension, contents = (
            self._validate_upload(file)
        )

        stored_filename = f"{uuid.uuid4().hex}{extension}"

        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)

        new_file_path = upload_dir / stored_filename
        old_file_path = Path(document.file_path)

        try:
            # Store the replacement before changing the database.
            new_file_path.write_bytes(contents)

            # Preserve the existing document record and its identity.
            document.original_filename = original_filename
            document.stored_filename = stored_filename
            document.file_path = str(new_file_path)
            document.file_type = extension.lstrip(".")
            document.file_size = len(contents)

            # Require a fresh review.
            document.review_status = "pending"
            document.rejection_category = None
            document.rejection_reason = None

            # Reset processing for the replacement file.
            document.processing_status = "pending"
            document.processing_error = None

            self.db.commit()
            self.db.refresh(document)

        except Exception:
            self.db.rollback()

            if new_file_path.exists():
                new_file_path.unlink(missing_ok=True)

            raise

        # Remove old vectors. Database approval status is already pending,
        # so students cannot access the document even if cleanup fails.
        try:
            self._remove_from_vector_index(document_id)
        except Exception:
            logger.exception(
                "Could not remove old vectors for document %s.",
                document_id,
            )

        # Remove the previous uploaded file.
        try:
            if old_file_path.exists():
                old_file_path.unlink()
        except OSError:
            logger.exception(
                "Could not delete the previous file for document %s.",
                document_id,
            )

        # Process the replacement file.
        try:
            self.process_document(document_id)
        except DocumentProcessingError:
            document = self.get_document(document_id)

        return document
    # ---------------------------------------------------------
    # DOCUMENT PROCESSING
    # ---------------------------------------------------------

    def process_document(
        self,
        document_id: int,
    ) -> Document:

        document = self.get_document(document_id)

        if document.processing_status == "completed":
            raise ResourceConflictError(
                "This document has already been processed."
            )

        document.processing_status = "processing"
        document.processing_error = None

        self.db.commit()
        self.db.refresh(document)

        try:
            self._ingest_document(
                document=document,
                review_status=document.review_status,
            )

            document.processing_status = "completed"
            document.processing_error = None

            self.db.commit()
            self.db.refresh(document)

            return document

        except Exception as error:
            self.db.rollback()

            logger.exception(
                "Document ingestion failed for document %s",
                document_id,
            )

            try:
                self._remove_from_vector_index(document_id)

            except Exception:
                logger.exception(
                    "Could not clean up partial index data "
                    "for document %s",
                    document_id,
                )

            failed_document = self.get_document(document_id)

            failed_document.processing_status = "failed"
            failed_document.processing_error = str(error)[:2000]

            self.db.commit()
            self.db.refresh(failed_document)

            raise DocumentProcessingError() from error

    # ---------------------------------------------------------
    # DOCUMENT RETRIEVAL
    # ---------------------------------------------------------

    def get_document(
        self,
        document_id: int,
    ) -> Document:

        document = self.repository.get_by_id(document_id)

        if document is None:
            raise ResourceNotFoundError(
                "Document not found."
            )

        return document



    def get_document_file(self, document_id: int) -> Document:
        """Retrieve a document and verify its uploaded file exists."""

        document = self.get_document(document_id)
        file_path = Path(document.file_path)

        if not file_path.is_file():
            raise ResourceNotFoundError(
                "The uploaded document file could not be found."
            )

        return document
    def list_documents(
        self,
        page: int = 1,
        page_size: int = 10,
        category_id: int | None = None,
        processing_status: str | None = None,
        review_status: str | None = None,
    ) -> DocumentListResponse:

        if page < 1:
            raise ApplicationValidationError(
                "Page must be at least 1."
            )

        if page_size < 1 or page_size > 100:
            raise ApplicationValidationError(
                "Page size must be between 1 and 100."
            )

        if review_status is not None and review_status not in {
            "pending",
            "approved",
            "rejected",
        }:
            raise ApplicationValidationError(
                "Invalid document review status."
            )

        filters = {
            "category_id": category_id,
            "processing_status": processing_status,
            "review_status": review_status,
        }

        items = self.repository.get_all(
            page=page,
            page_size=page_size,
            **filters,
        )

        total = self.repository.count(**filters)

        total_pages = math.ceil(total / page_size)

        return DocumentListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    # ---------------------------------------------------------
    # DOCUMENT UPDATE
    # ---------------------------------------------------------

    def update_document(
        self,
        document_id: int,
        update_data: DocumentUpdate,
    ) -> Document:

        document = self.get_document(document_id)

        changes = update_data.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )

        if not changes:
            raise ApplicationValidationError(
                "No valid document updates were provided."
            )

        if "title" in changes:
            changes["title"] = changes["title"].strip()

            if len(changes["title"]) < 2:
                raise ApplicationValidationError(
                    "Document title must contain at least "
                    "two characters."
                )

        category_changed = (
            "category_id" in changes
            and changes["category_id"] != document.category_id
        )

        if "category_id" in changes:
            self._get_category(changes["category_id"])

        if category_changed:
            # Remove old category metadata before changing the
            # database record.
            self._remove_from_vector_index(document_id)

            changes["review_status"] = "pending"
            changes["rejection_category"] = None
            changes["rejection_reason"] = None
            changes["processing_status"] = "pending"
            changes["processing_error"] = None

        document = self.repository.update(
            document,
            changes,
        )

        self.db.commit()
        self.db.refresh(document)

        if category_changed:
            try:
                document = self.process_document(document.id)

            except DocumentProcessingError:
                document = self.get_document(document.id)

        return document

    # ---------------------------------------------------------
    # DOCUMENT APPROVAL
    # ---------------------------------------------------------

    def approve_document(
        self,
        document_id: int,
    ) -> Document:

        document = self.get_document(document_id)

        if document.review_status == "approved":
            raise ResourceConflictError(
                "This document is already approved."
            )

        if document.review_status == "rejected":
            raise ApplicationValidationError(
                "A rejected document cannot be approved directly. "
                "Upload it again for a new review."
            )

        if document.processing_status != "completed":
            raise ApplicationValidationError(
                "Only successfully processed documents can be approved."
            )

        # Keep the database status pending while rebuilding the
        # vector nodes with approved metadata.
        document.processing_status = "processing"
        document.processing_error = None

        self.db.commit()
        self.db.refresh(document)

        try:
            # Remove the old pending nodes first.
            self._remove_from_vector_index(document_id)

            # Re-ingest with approved metadata.
            self._ingest_document(
                document=document,
                review_status="approved",
            )

            # Only approve in the database after indexing succeeds.
            document.review_status = "approved"
            document.rejection_category = None
            document.rejection_reason = None
            document.processing_status = "completed"
            document.processing_error = None

            self.db.commit()
            self.db.refresh(document)

            return document

        except Exception as error:
            self.db.rollback()

            logger.exception(
                "Approval and vector re-indexing failed "
                "for document %s",
                document_id,
            )

            try:
                self._remove_from_vector_index(document_id)

            except Exception:
                logger.exception(
                    "Could not clean up failed approval index "
                    "for document %s",
                    document_id,
                )

            failed_document = self.get_document(document_id)

            failed_document.review_status = "pending"
            failed_document.rejection_category = None
            failed_document.rejection_reason = None
            failed_document.processing_status = "failed"
            failed_document.processing_error = (
                f"Approval indexing failed: {str(error)[:1800]}"
            )

            self.db.commit()
            self.db.refresh(failed_document)

            raise DocumentProcessingError() from error
     
     
    # APPROVAL REVOCATION

    def revoke_approval(self, document_id: int) -> Document:
        """Return an approved document to pending review."""

        document = self.get_document(document_id)

        if document.review_status != "approved":
            raise ResourceConflictError(
                "Only approved documents can have their approval revoked."
            )

        # Revoke database access first.
        # ChatService checks this status before generating answers.
        document.review_status = "pending"
        document.rejection_category = None
        document.rejection_reason = None

        self.db.commit()
        self.db.refresh(document)

        # Remove stale approved vectors as cleanup.
        # Failure here must not restore student access.
        try:
            self._remove_from_vector_index(document_id)
        except Exception:
            logger.exception(
                "Approval was revoked for document %s, "
                "but vector cleanup failed.",
                document_id,
            )

        return document


    # ---------------------------------------------------------
    # DOCUMENT REJECTION
    # ---------------------------------------------------------

    def reject_document(
        self,
        document_id: int,
        rejection_category: str,
        rejection_reason: str | None = None,
    ) -> Document:

        document = self.get_document(document_id)

        if document.review_status == "rejected":
            raise ResourceConflictError(
                "This document has already been rejected."
            )

        if document.review_status == "approved":
            raise ApplicationValidationError(
                "An approved document must be returned to pending "
                "review before rejection."
            )

        if document.processing_status != "completed":
            raise ApplicationValidationError(
                "Only successfully processed documents can be rejected."
            )

        if rejection_category not in REJECTION_CATEGORIES:
            raise ApplicationValidationError(
                "Invalid rejection category."
            )

        if rejection_reason is not None:
            rejection_reason = rejection_reason.strip()

            if not rejection_reason:
                rejection_reason = None

        document.review_status = "rejected"
        document.rejection_category = rejection_category
        document.rejection_reason = rejection_reason

        self.db.commit()
        self.db.refresh(document)

        # The database is updated first so the document is rejected
        # even if vector cleanup encounters an error.
        try:
            self._remove_from_vector_index(document_id)

        except Exception:
            logger.exception(
                "Rejected document %s could not be removed "
                "from the vector index",
                document_id,
            )

        return document

    # ---------------------------------------------------------
    # DOCUMENT DELETION
    # ---------------------------------------------------------

    def delete_document(
        self,
        document_id: int,
    ) -> None:

        document = self.get_document(document_id)

        self._remove_from_vector_index(document_id)

        file_path = Path(document.file_path)

        self.repository.delete(document)
        self.db.commit()

        try:
            file_path.unlink(missing_ok=True)

        except OSError:
            logger.exception(
                "Document record %s was deleted, but its file "
                "could not be removed: %s",
                document_id,
                file_path,
            )
