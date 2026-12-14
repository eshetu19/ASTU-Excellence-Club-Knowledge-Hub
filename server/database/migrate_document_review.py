
from sqlalchemy import inspect, text
from sqlalchemy.engine import make_url

from server.core.config import settings
from server.database.connection import engine


def migrate_document_review() -> None:
    url = make_url(settings.DATABASE_URL)

    if url.get_backend_name() != "sqlite":
        raise RuntimeError("This migration currently supports SQLite only.")

    inspector = inspect(engine)

    if "documents" not in inspector.get_table_names():
        raise RuntimeError("The documents table does not exist.")

    columns = {column["name"] for column in inspector.get_columns("documents")}

    new_columns = {
        "review_status",
        "rejection_category",
        "rejection_reason",
    }

    if new_columns.issubset(columns):
        print("Migration already applied. No changes made.")
        return

    required_old_columns = {
        "visibility",
        "verification_status",
        "approved_for_public",
        "processing_status",
    }

    if not required_old_columns.issubset(columns):
        raise RuntimeError(
            "Unexpected documents schema. Migration stopped without changes."
        )

    with engine.begin() as connection:
        connection.execute(text("PRAGMA foreign_keys=OFF"))

        try:
            connection.execute(text("""
                CREATE TABLE documents_new (
                    id INTEGER NOT NULL PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    original_filename VARCHAR(255) NOT NULL,
                    stored_filename VARCHAR(255) NOT NULL UNIQUE,
                    file_path VARCHAR(1000) NOT NULL,
                    file_type VARCHAR(20) NOT NULL,
                    file_size INTEGER NOT NULL,
                    category_id INTEGER NOT NULL,
                    admin_id INTEGER NOT NULL,

                    review_status VARCHAR(20) NOT NULL DEFAULT 'pending',
                    rejection_category VARCHAR(50),
                    rejection_reason TEXT,

                    processing_status VARCHAR(30) NOT NULL DEFAULT 'pending',
                    processing_error TEXT,

                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

                    FOREIGN KEY(category_id) REFERENCES categories(id),
                    FOREIGN KEY(admin_id) REFERENCES admins(id)
                )
            """))

            connection.execute(text("""
                INSERT INTO documents_new (
                    id,
                    title,
                    original_filename,
                    stored_filename,
                    file_path,
                    file_type,
                    file_size,
                    category_id,
                    admin_id,
                    review_status,
                    rejection_category,
                    rejection_reason,
                    processing_status,
                    processing_error,
                    created_at,
                    updated_at
                )
                SELECT
                    id,
                    title,
                    original_filename,
                    stored_filename,
                    file_path,
                    file_type,
                    file_size,
                    category_id,
                    admin_id,
                    CASE
                        WHEN visibility = 'public'
                         AND verification_status = 'verified'
                         AND approved_for_public = 1
                        THEN 'approved'
                        ELSE 'pending'
                    END,
                    NULL,
                    NULL,
                    processing_status,
                    processing_error,
                    created_at,
                    updated_at
                FROM documents
            """))

            connection.execute(text("DROP TABLE documents"))
            connection.execute(
                text("ALTER TABLE documents_new RENAME TO documents")
            )

            connection.execute(text(
                "CREATE INDEX ix_documents_id ON documents (id)"
            ))
            connection.execute(text(
                "CREATE INDEX ix_documents_category_id ON documents (category_id)"
            ))
            connection.execute(text(
                "CREATE INDEX ix_documents_admin_id ON documents (admin_id)"
            ))

        finally:
            connection.execute(text("PRAGMA foreign_keys=ON"))

    print("Document review migration completed successfully.")


if __name__ == "__main__":
    migrate_document_review()
