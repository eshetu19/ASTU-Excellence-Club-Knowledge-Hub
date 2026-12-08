
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from server.models.document import Document


class DocumentRepository:
    

    def __init__(self, db: Session):
        self.db = db

    def create(self, **document_data) -> Document:
        

        document = Document(**document_data)

        self.db.add(document)
        self.db.flush()
        self.db.refresh(document)

        return document

    def get_by_id(self, document_id: int) -> Document | None:
        

        return self.db.get(Document, document_id)

    def get_all(
        self,
        page: int = 1,
        page_size: int = 10,
        category_id: int | None = None,
        visibility: str | None = None,
        processing_status: str | None = None,
        verification_status: str | None = None,
    ) -> list[Document]:
        

        statement = select(Document)

        if category_id is not None:
            statement = statement.where(
                Document.category_id == category_id
            )

        if visibility is not None:
            statement = statement.where(
                Document.visibility == visibility
            )

        if processing_status is not None:
            statement = statement.where(
                Document.processing_status == processing_status
            )

        if verification_status is not None:
            statement = statement.where(
                Document.verification_status == verification_status
            )

        offset = (page - 1) * page_size

        statement = (
            statement
            .order_by(Document.created_at.desc(), Document.id.desc())
            .offset(offset)
            .limit(page_size)
        )

        return list(self.db.scalars(statement).all())

    def update(
        self,
        document: Document,
        update_data: dict,
    ) -> Document:
        

        for field, value in update_data.items():
            if hasattr(Document, field):
                setattr(document, field, value)

        self.db.flush()
        self.db.refresh(document)

        return document

    def delete(self, document: Document) -> None:
        

        self.db.delete(document)
        self.db.flush()

    def count(
        self,
        category_id: int | None = None,
        visibility: str | None = None,
        processing_status: str | None = None,
        verification_status: str | None = None,
    ) -> int:
        

        statement = select(func.count()).select_from(Document)

        if category_id is not None:
            statement = statement.where(
                Document.category_id == category_id
            )

        if visibility is not None:
            statement = statement.where(
                Document.visibility == visibility
            )

        if processing_status is not None:
            statement = statement.where(
                Document.processing_status == processing_status
            )

        if verification_status is not None:
            statement = statement.where(
                Document.verification_status == verification_status
            )

        return self.db.scalar(statement) or 0
