
class AppException(Exception):
    
    status_code = 500
    error_code = "application_error"
    default_message = "An unexpected application error occurred."

    def __init__(self, message: str | None = None):
        self.message = message or self.default_message
        super().__init__(self.message)


class AuthenticationError(AppException):
    

    status_code = 401
    error_code = "authentication_error"
    default_message = "Authentication is required."


class PermissionDeniedError(AppException):
    

    status_code = 403
    error_code = "permission_denied"
    default_message = "You do not have permission to perform this action."


class ResourceNotFoundError(AppException):
    

    status_code = 404
    error_code = "resource_not_found"
    default_message = "The requested resource was not found."


class ResourceConflictError(AppException):
    

    status_code = 409
    error_code = "resource_conflict"
    default_message = "The requested operation conflicts with existing data."


class ApplicationValidationError(AppException):
    

    status_code = 422
    error_code = "application_validation_error"
    default_message = "The requested operation contains invalid data."


class DocumentProcessingError(AppException):
    

    status_code = 500
    error_code = "document_processing_error"
    default_message = "Document processing failed. Please try again later."


class AIProviderUnavailableError(AppException):
    

    status_code = 503
    error_code = "ai_provider_unavailable"
    default_message = (
        "The AI assistant is temporarily unavailable. Please try again later."
    )
