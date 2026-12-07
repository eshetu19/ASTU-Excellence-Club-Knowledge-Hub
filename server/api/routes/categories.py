
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from server.database.connection import get_db
from server.models.category import Category


router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
)


@router.get("/")
def list_categories(
    db: Session = Depends(get_db),
):
    """
    Return all active categories for public browsing.
    """

    statement = (
        select(Category)
        .where(Category.is_active.is_(True))
        .order_by(Category.name.asc())
    )

    categories = db.scalars(statement).all()

    return [
        {
            "id": category.id,
            "name": category.name,
            "slug": category.slug,
            "description": category.description,
        }
        for category in categories
    ]
