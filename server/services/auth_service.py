import secrets


from server.schemas.auth import AdminRegistration
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from server.core.config import settings
from server.core.security import (
    create_access_token,
    get_password_hash,
    verify_password,
)
from server.database.repositories.admin_repository import AdminRepository
from server.models.admin import Admin
from server.schemas.auth import AdminCreate, Token


class AuthService:
    

    def __init__(self, db: Session):
        self.db = db
        self.admin_repository = AdminRepository(db)

    def create_admin(self, admin_data: AdminCreate) -> Admin:
        

        normalized_email = str(admin_data.email).strip().lower()

        existing_admin = self.admin_repository.get_by_email(
            normalized_email
        )

        if existing_admin is not None:
            raise ValueError("An administrator with this email already exists.")

        hashed_password = get_password_hash(admin_data.password)

        try:
            admin = self.admin_repository.create(
                email=normalized_email,
                hashed_password=hashed_password,
            )

            self.db.commit()
            self.db.refresh(admin)

            return admin

        except IntegrityError:
            self.db.rollback()
            raise ValueError(
                "An administrator with this email already exists."
            )

        except Exception:
            self.db.rollback()
            raise
        
        
    def register_admin(self, registration_data: AdminRegistration) -> Admin:
        configured_code = settings.ADMIN_INVITATION_CODE

        if configured_code is None:
           raise RuntimeError("Admin registration is not configured.")

        expected_code = configured_code.get_secret_value()
        supplied_code = registration_data.invitation_code

        if not expected_code.strip():
           raise RuntimeError("Admin registration is not configured.")

        if not secrets.compare_digest(
           supplied_code.encode("utf-8"),
           expected_code.encode("utf-8"),
        ):
           raise ValueError("Invalid invitation code.")

        admin_data = AdminCreate(
          email=registration_data.email,
          password=registration_data.password,
        )

        return self.create_admin(admin_data)

    def login(
        self,
        email: str,
        password: str,
    ) -> Token:
        

        normalized_email = email.strip().lower()

        admin = self.admin_repository.get_by_email(
            normalized_email
        )

        
        if admin is None or not verify_password(
            password,
            admin.hashed_password,
        ):
            raise ValueError("Invalid email or password.")

        if not admin.is_active:
            raise ValueError("Invalid email or password.")

        access_token = create_access_token(
            subject=str(admin.id)
        )

        return Token(
            access_token=access_token,
            token_type="bearer",
        )
