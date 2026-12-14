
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
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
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


ReviewStatus = Literal["pending", "approved", "rejected"]

RejectionCategory = Literal[
    "confidential_info",
    "inaccurate_or_outdated",
    "not_relevant",
    "incomplete_or_unreadable",
    "other",
]


class DocumentRejectionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rejection_category: RejectionCategory
    rejection_reason: str | None = Field(
        default=None,
        max_length=2000,
    )


def get_document_service(
    request: Request,
    db: Session = Depends(get_db),
) -> DocumentService:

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


def get_database_document_service(
    db: Session = Depends(get_db),
) -> DocumentService:
    """Create a document service without requiring AI models."""

    return DocumentService(db=db)


DatabaseOnlyDocumentServiceDependency = Depends(
    get_database_document_service
)


@router.get(
    "/",
    response_model=DocumentListResponse,
)
def list_documents(
    current_admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    category_id: int | None = Query(default=None, gt=0),
    review_status: ReviewStatus | None = None,
    processing_status: Literal[
        "pending",
        "processing",
        "completed",
        "failed",
    ] | None = None,
    service: DocumentService = DocumentServiceDependency,
):

    return service.list_documents(
        page=page,
        page_size=page_size,
        category_id=category_id,
        processing_status=processing_status,
        review_status=review_status,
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

    return service.get_document(document_id)


@router.get("/{document_id}/preview")
def preview_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service:DocumentService = DatabaseOnlyDocumentServiceDependency,
):
    document = service.get_document_file(document_id)

    return FileResponse(
        path=document.file_path,
        media_type="application/pdf"
        if document.file_type.lower() == "pdf"
        else "application/octet-stream",
        filename=document.original_filename,
        content_disposition_type="inline",
    )


@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service:  DocumentService = DatabaseOnlyDocumentServiceDependency,
):
    document = service.get_document_file(document_id)

    return FileResponse(
        path=document.file_path,
        media_type="application/octet-stream",
        filename=document.original_filename,
        content_disposition_type="attachment",
    )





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
    service: DocumentService = DocumentServiceDependency,
):

    document_data = DocumentCreate(
        title=title,
        category_id=category_id,
    )

    return service.upload_document(
        file=file,
        document_data=document_data,
        admin_id=current_admin.id,
    )


@router.put("/{document_id}/file", response_model=DocumentResponse)
def replace_document_file(
    document_id: int,
    current_admin: CurrentAdmin,
    file: UploadFile = File(...),
    service: DocumentService = DocumentServiceDependency,
):
    return service.replace_document_file(
        document_id=document_id,
        file=file,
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

    return service.approve_document(document_id)


@router.post("/{document_id}/revoke-approval", response_model=DocumentResponse)
def revoke_approval_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):
    return service.revoke_approval(document_id)



@router.post(
    "/{document_id}/reject",
    response_model=DocumentResponse,
)
def reject_document(
    document_id: int,
    rejection_data: DocumentRejectionRequest,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):

    return service.reject_document(
        document_id=document_id,
        rejection_category=rejection_data.rejection_category,
        rejection_reason=rejection_data.rejection_reason,
    )


@router.post(
    "/{document_id}/process",
    response_model=DocumentResponse,
)
def process_document(
    document_id: int,
    current_admin: CurrentAdmin,
    service: DocumentService = DocumentServiceDependency,
):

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

    service.delete_document(document_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
