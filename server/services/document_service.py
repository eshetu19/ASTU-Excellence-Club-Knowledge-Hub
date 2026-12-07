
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


class DocumentService:
    """Business logic for document management and AI ingestion."""

    def __init__(
        self,
        db: Session,
        embed_model: BaseEmbedding,
    ):
        self.db = db
        self.embed_model = embed_model
        self.repository = DocumentRepository(db)

    # ---------------------------------------------------------
    # Validation helpers
    # ---------------------------------------------------------

    def _get_category(self, category_id: int) -> Category:
        """Retrieve an active document category."""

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
        """Validate an uploaded file and return its safe metadata."""

        if not file.filename:
            raise ApplicationValidationError(
                "A filename is required."
            )

        # Handle both Windows and Unix-style filename paths.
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
    # Document upload
    # ---------------------------------------------------------

    def upload_document(
        self,
        file: UploadFile,
        document_data: DocumentCreate,
        admin_id: int,
    ) -> Document:
        """
        Store an original document, create its database record,
        and initiate AI ingestion.
        """

        category = self._get_category(document_data.category_id)

        original_filename, extension, contents = (
            self._validate_upload(file)
        )

        title = document_data.title.strip()

        if len(title) < 2:
            raise ApplicationValidationError(
                "Document title must contain at least two characters."
            )

        # Never use the original filename as the storage filename.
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
                visibility=document_data.visibility,
                verification_status="provisional",
                approved_for_public=False,
                processing_status="pending",
            )

            self.db.commit()
            self.db.refresh(document)

        except Exception:
            self.db.rollback()

            if file_path.exists():
                file_path.unlink(missing_ok=True)

            raise

        # Ingestion is separate from the database transaction.
        try:
            self.process_document(document.id)

        except DocumentProcessingError:
            # The document record remains available with failed status.
            document = self.get_document(document.id)

        return document

    # ---------------------------------------------------------
    # AI ingestion
    # ---------------------------------------------------------

    def process_document(self, document_id: int) -> Document:
        """Ingest a document and update its processing status."""

        document = self.get_document(document_id)

        if document.processing_status == "completed":
            raise ResourceConflictError(
                "This document has already been processed."
            )

        category = self._get_category(document.category_id)

        document.processing_status = "processing"
        document.processing_error = None

        self.db.commit()
        self.db.refresh(document)

        metadata = {
            "document_id": str(document.id),
            "category": category.name,
            "visibility": document.visibility,
            "verification_status": document.verification_status,
            "approved_for_public": document.approved_for_public,
        }

        try:
            ingest_document(
                file_path=document.file_path,
                embed_model=self.embed_model,
                metadata=metadata,
                persist_dir=settings.VECTOR_STORE_DIR,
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

            # Attempt to remove partially indexed content.
            try:
                self._remove_from_vector_index(document_id)
            except Exception:
                logger.exception(
                    "Could not clean up partial index data for document %s",
                    document_id,
                )

            failed_document = self.get_document(document_id)

            failed_document.processing_status = "failed"
            failed_document.processing_error = str(error)[:2000]

            self.db.commit()
            self.db.refresh(failed_document)

            raise DocumentProcessingError() from error

    # ---------------------------------------------------------
    # Vector index cleanup
    # ---------------------------------------------------------

    def _remove_from_vector_index(
        self,
        document_id: int,
    ) -> None:
        """
        Remove all indexed source documents belonging to a
        database document, including individual PDF pages.
        """

        index_dir = Path(settings.VECTOR_STORE_DIR)

        if not index_dir.exists() or not any(index_dir.iterdir()):
            return

        index = load_index(
            embed_model=self.embed_model,
            persist_dir=index_dir,
        )

        ref_doc_info = index.docstore.get_all_ref_doc_info()

        document_prefix = f"{document_id}:page:"
        document_id_string = str(document_id)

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

    # ---------------------------------------------------------
    # Retrieval and pagination
    # ---------------------------------------------------------

    def get_document(self, document_id: int) -> Document:
        """Retrieve a document or raise a not-found exception."""

        document = self.repository.get_by_id(document_id)

        if document is None:
            raise ResourceNotFoundError(
                "Document not found."
            )

        return document

    def list_documents(
        self,
        page: int = 1,
        page_size: int = 10,
        category_id: int | None = None,
        visibility: str | None = None,
        processing_status: str | None = None,
        verification_status: str | None = None,
    ) -> DocumentListResponse:
        """Retrieve filtered and paginated documents."""

        if page < 1:
            raise ApplicationValidationError(
                "Page must be at least 1."
            )

        if page_size < 1 or page_size > 100:
            raise ApplicationValidationError(
                "Page size must be between 1 and 100."
            )

        filters = {
            "category_id": category_id,
            "visibility": visibility,
            "processing_status": processing_status,
            "verification_status": verification_status,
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
    # Document updates
    # ---------------------------------------------------------

    def update_document(
        self,
        document_id: int,
        update_data: DocumentUpdate,
    ) -> Document:
        """Update permitted document metadata."""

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
                    "Document title must contain at least two characters."
                )

        if "category_id" in changes:
            self._get_category(changes["category_id"])

        if changes.get("visibility") == "private":
            # A later public transition requires fresh approval.
            changes["approved_for_public"] = False

        elif changes.get("visibility") == "public":
            if (
                not document.approved_for_public
                or document.verification_status != "verified"
            ):
                raise ApplicationValidationError(
                    "A document must be verified and approved "
                    "before becoming public."
                )

        document = self.repository.update(
            document,
            changes,
        )

        self.db.commit()
        self.db.refresh(document)

        return document

    # ---------------------------------------------------------
    # Public approval
    # ---------------------------------------------------------

    def approve_document(self, document_id: int) -> Document:
        """
        Verify and approve a successfully processed document
        for public access.
        """

        document = self.get_document(document_id)

        if document.processing_status != "completed":
            raise ApplicationValidationError(
                "Only successfully processed documents can be approved."
            )

        document.verification_status = "verified"
        document.approved_for_public = True
        document.visibility = "public"

        self.db.commit()
        self.db.refresh(document)

        return document

    # ---------------------------------------------------------
    # Document deletion
    # ---------------------------------------------------------

    def delete_document(self, document_id: int) -> None:
        """Delete a document and coordinate index/file cleanup."""

        document = self.get_document(document_id)

        # Remove indexed content before deleting the database record.
        self._remove_from_vector_index(document_id)

        file_path = Path(document.file_path)

        self.repository.delete(document)
        self.db.commit()

        # Remove the original file after the database commit.
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            logger.exception(
                "Document record %s was deleted, but its file "
                "could not be removed: %s",
                document_id,
                file_path,
            )
