from sqlalchemy import select
from server.database.connection import SessionLocal


from server.models.admin import Admin
from server.models.category import Category
from server.models.document import Document
INITIAL_CATEGORIES = [
    {
        "name": "Club Overview",
        "slug": "club-overview",
        "description": (
            "Official information about ASTU Excellence Club, "
            "including its history, mission, structure, and membership."
        ),
    },
    {
        "name": "Divisions",
        "slug": "divisions",
        "description": (
            "Information about club divisions, their responsibilities, "
            "activities, and membership."
        ),
    },
    {
        "name": "Programs & Events",
        "slug": "programs-events",
        "description": (
            "Club programs, workshops, bootcamps, competitions, "
            "and organized events."
        ),
    },
    {
        "name": "Tutorials & Learning Resources",
        "slug": "tutorials-learning-resources",
        "description": (
            "Technical tutorials, educational materials, and "
            "learning resources for students."
        ),
    },
    {
        "name": "Community Services",
        "slug": "community-services",
        "description": (
            "Community outreach, high-school education, "
            "and student support initiatives."
        ),
    },
    {
        "name": "Policies & Official Documents",
        "slug": "policies-official-documents",
        "description": (
            "Official club policies, guidelines, administrative "
            "records, and approved documents."
        ),
    },
]


def seed_categories():
    db = SessionLocal()

    try:
        created_count = 0

        for category_data in INITIAL_CATEGORIES:
            existing = db.scalar(
                select(Category).where(
                    Category.slug == category_data["slug"]
                )
            )

            if existing:
                print(f"Already exists: {category_data['name']}")
                continue

            category = Category(
                **category_data,
                is_active=True,
            )

            db.add(category)
            created_count += 1

        db.commit()

        print("\nCategory seeding completed!")
        print(f"New categories created: {created_count}")

        categories = db.scalars(
            select(Category).order_by(Category.id)
        ).all()

        print("\nAvailable categories:")
        for category in categories:
            print(f"{category.id}. {category.name} ({category.slug})")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_categories()
