
from sqlalchemy import select
from sqlalchemy.orm import Session

from server.models.admin import Admin


class AdminRepository:
    

    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> Admin | None:
        

        normalized_email = email.strip().lower()

        statement = select(Admin).where(
            Admin.email == normalized_email
        )

        return self.db.scalar(statement)

    def get_by_id(self, admin_id: int) -> Admin | None:
        

        return self.db.get(Admin, admin_id)

    def create(
        self,
        email: str,
        hashed_password: str,
    ) -> Admin:
        

        admin = Admin(
            email=email.strip().lower(),
            hashed_password=hashed_password,
        )

        self.db.add(admin)

        
        self.db.flush()

       
        self.db.refresh(admin)

        return admin
