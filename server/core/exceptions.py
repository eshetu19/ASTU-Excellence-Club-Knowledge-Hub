
class AppException(Exception):
    """Base class for application-specific exceptions."""

    status_code = 500
    error_code = "application_error"
    default_message = "An unexpected application error occurred."

    def __init__(self, message: str | None = None):
        self.message = message or self.default_message
        super().__init__(self.message)


class AuthenticationError(AppException):
    """Raised when authentication is missing or invalid."""

    status_code = 401
    error_code = "authentication_error"
    default_message = "Authentication is required."


class PermissionDeniedError(AppException):
    """Raised when an authenticated user lacks permission."""

    status_code = 403
    error_code = "permission_denied"
    default_message = "You do not have permission to perform this action."


class ResourceNotFoundError(AppException):
    """Raised when a requested resource does not exist."""

    status_code = 404
    error_code = "resource_not_found"
    default_message = "The requested resource was not found."


class ResourceConflictError(AppException):
    """Raised when an operation conflicts with existing data."""

    status_code = 409
    error_code = "resource_conflict"
    default_message = "The requested operation conflicts with existing data."


class ApplicationValidationError(AppException):
    """Raised when an application-level business rule is violated."""

    status_code = 422
    error_code = "application_validation_error"
    default_message = "The requested operation contains invalid data."


class DocumentProcessingError(AppException):
    """Raised when document ingestion or indexing fails."""

    status_code = 500
    error_code = "document_processing_error"
    default_message = "Document processing failed. Please try again later."
