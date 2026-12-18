
import logging
import secrets
import shutil
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from seed_categories import INITIAL_CATEGORIES
from server.core.config import settings
from server.core.security import get_password_hash
from server.models.admin import Admin
from server.models.category import Category
from server.models.document import Document
from server.services.document_service import DocumentService


logger = logging.getLogger(__name__)

DEMO_FILENAME = "astu_excellence_club_demo.txt"
DEMO_TITLE = "ASTU Excellence Club Demo Knowledge Base"


def initialize_demo_knowledge_base(
    db: Session,
    embed_model,
) -> None:
   

    project_root = Path(__file__).resolve().parents[2]

    sample_path = (
        project_root
        / "storage"
        / "sample_documents"
        / "astu_excellence_club_sample.txt"
    )

    if not sample_path.is_file():
        raise FileNotFoundError(
            f"Demo sample document not found: {sample_path}"
        )

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    demo_file_path = upload_dir / DEMO_FILENAME

    
    if not demo_file_path.is_file():
        shutil.copy2(sample_path, demo_file_path)

    
    for category_data in INITIAL_CATEGORIES:
        category = db.scalar(
            select(Category).where(
                Category.slug == category_data["slug"]
            )
        )

        if category is None:
            db.add(
                Category(
                    **category_data,
                    is_active=True,
                )
            )

    db.commit()

    
    # Demo content must be available even before a human admin registers.
    # This inactive internal account exists only to satisfy the document
    # ownership foreign key; it cannot be used to log in.
    demo_admin = db.scalar(
        select(Admin).where(Admin.is_active.is_(True))
    )

    if demo_admin is None:
        system_admin_email = "demo-seed@system.invalid"
        demo_admin = db.scalar(
            select(Admin).where(Admin.email == system_admin_email)
        )

        if demo_admin is None:
            demo_admin = Admin(
                email=system_admin_email,
                hashed_password=get_password_hash(
                    secrets.token_urlsafe(48)
                ),
                is_active=False,
            )
            db.add(demo_admin)
            db.commit()
            db.refresh(demo_admin)

    
    document = db.scalar(
        select(Document).where(
            Document.stored_filename == DEMO_FILENAME
        )
    )

    category = db.scalar(
        select(Category).where(
            Category.slug == "club-overview"
        )
    )

    if category is None:
        raise RuntimeError(
            "Demo document category was not created."
        )

    if document is None:
        document = Document(
            title=DEMO_TITLE,
            original_filename=DEMO_FILENAME,
            stored_filename=DEMO_FILENAME,
            file_path=str(demo_file_path),
            file_type="txt",
            file_size=demo_file_path.stat().st_size,
            category_id=category.id,
            admin_id=demo_admin.id,
            review_status="pending",
            processing_status="pending",
        )

        db.add(document)
        db.commit()
        db.refresh(document)

    else:
        
        document.admin_id = demo_admin.id
        document.file_path = str(demo_file_path)
        document.file_size = demo_file_path.stat().st_size
        db.commit()

    document_service = DocumentService(
        db=db,
        embed_model=embed_model,
    )

    index_dir = Path(settings.VECTOR_STORE_DIR)

    index_exists = (
        index_dir.is_dir()
        and any(index_dir.iterdir())
    )

    
    if (
        document.review_status == "approved"
        and document.processing_status == "completed"
        and not index_exists
    ):
        document.review_status = "pending"
        document.processing_status = "pending"
        document.processing_error = None
        db.commit()

   
    if document.review_status == "rejected":
        document.review_status = "pending"
        document.processing_status = "pending"
        document.rejection_category = None
        document.rejection_reason = None
        document.processing_error = None
        db.commit()

    
    if (
        document.review_status == "approved"
        and document.processing_status == "completed"
        and index_exists
    ):
        logger.info(
            "Demo knowledge base is already initialized."
        )
        return

    
    if document.review_status == "approved":
        document.review_status = "pending"
        document.processing_status = "pending"
        document.processing_error = None
        db.commit()

    if document.processing_status != "completed":
        document.processing_status = "pending"
        document.processing_error = None
        db.commit()

        document_service.process_document(document.id)

    
    document_service.approve_document(document.id)

    logger.info(
        "Demo knowledge base initialized successfully."
    )
