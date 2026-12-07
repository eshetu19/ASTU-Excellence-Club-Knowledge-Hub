
from sqlalchemy import select
from sqlalchemy.orm import Session

from server.models.admin import Admin


class AdminRepository:
    """Database operations for administrator records."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> Admin | None:
        """Find an administrator by email address."""

        normalized_email = email.strip().lower()

        statement = select(Admin).where(
            Admin.email == normalized_email
        )

        return self.db.scalar(statement)

    def get_by_id(self, admin_id: int) -> Admin | None:
        """Find an administrator by primary key."""

        return self.db.get(Admin, admin_id)

    def create(
        self,
        email: str,
        hashed_password: str,
    ) -> Admin:
        """Create an administrator using a pre-hashed password."""

        admin = Admin(
            email=email.strip().lower(),
            hashed_password=hashed_password,
        )

        self.db.add(admin)

        # Send pending changes to the database without committing.
        self.db.flush()

        # Refresh database-generated fields.
        self.db.refresh(admin)

        return admin
