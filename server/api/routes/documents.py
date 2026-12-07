
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from server.api.dependencies import CurrentAdmin
from server.database.connection import get_db
from server.schemas.document import (
    DocumentCreate,
    DocumentListResponse,
    DocumentResponse,
    DocumentUpdate,
)
from server.services.document_service import DocumentService


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


def get_document_service(
    request: Request,
    db: Session = Depends(get_db),
) -> DocumentService:
    """
    Build the document service using the shared
    application embedding model.
    """

    embed_model = getattr(
        request.app.state,
        "embed_model",
        None,
    )

    if embed_model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The document processing service is unavailable.",
        )

    return DocumentService(
        db=db,
        embed_model=embed_model,
    )


DocumentServiceDependency = Depends(get_document_service)


@router.get(
    "/",
    response_model=DocumentListResponse,
)
def list_documents(
    current_admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    category_id: int | None = Query(default=None, gt=0),
    visibility: Literal["private", "public"] | None = None,
    processing_status: Literal[
        "pending",
        "processing",
        "completed",
        "failed",
    ] | None = None,
    verification_status: Literal[
        "provisional",
        "verified",
    ] | None = None,
    service: DocumentService = DocumentServiceDependency,
):
    """
    List documents with optional filters.
    Only authenticated administrators can access this endpoint.
    """

    return service.list_documents(
        page=page,
        page_size=page_size,
        category_id=category_id,
        visibility=visibility,
        processing_status=processing_status,
        verification_status=verification_status,
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
def get_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):
    """
    Retrieve one document by its database ID.
    """

    return service.get_document(document_id)


@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    current_admin: CurrentAdmin,
    file: UploadFile = File(...),
    title: str = Form(min_length=2, max_length=255),
    category_id: int = Form(gt=0),
    visibility: Literal["private", "public"] = Form(
        default="private"
    ),
    service: DocumentService = DocumentServiceDependency,
):
    """
    Upload a document and start its ingestion process.
    """

    document_data = DocumentCreate(
        title=title,
        category_id=category_id,
        visibility=visibility,
    )

    return service.upload_document(
        file=file,
        document_data=document_data,
        admin_id=current_admin.id,
    )


@router.patch(
    "/{document_id}",
    response_model=DocumentResponse,
)
def update_document(
    document_id: int,
    update_data: DocumentUpdate,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):
    """
    Update document metadata.
    """

    return service.update_document(
        document_id=document_id,
        update_data=update_data,
    )


@router.post(
    "/{document_id}/approve",
    response_model=DocumentResponse,
)
def approve_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):
    """
    Verify and approve a successfully processed document
    for public knowledge-base access.
    """

    return service.approve_document(document_id)


@router.post(
    "/{document_id}/process",
    response_model=DocumentResponse,
)
def process_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):
    """
    Retry processing a document that has not completed ingestion.
    """

    return service.process_document(document_id)


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):
    """
    Delete the document, its indexed content, and its stored file.
    """

    service.delete_document(document_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
