class BaseAPIException(Exception):
    """Base class for all custom API exceptions."""
    def __init__(self, message: str, status_code: int):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class VehicleNotFound(BaseAPIException):
    def __init__(self, message: str = "Vehicle not found"):
        super().__init__(
            message=message, 
            status_code=404
        )

class InvalidID(BaseAPIException):
    def __init__(self, message: str = "The provided ID has an invalid format"):
        super().__init__(
            message=message, 
            status_code=400
        )

class DatabaseError(BaseAPIException):
    """Exceção lançada para falhas inesperadas de conexão ou infraestrutura do banco."""
    def __init__(self, message: str = "An internal database error occurred"):
        super().__init__(
            message=message, 
            status_code=500
        )

class VehicleAlreadyExists(BaseAPIException):
    def __init__(self, message: str = "The vehicle already exists"):
        super().__init__(
            message=message, 
            status_code=409
        )

class ExternalAPIError(BaseAPIException):
    """Exception raised when external API calls fail."""
    def __init__(self, message: str = "External API error occurred"):
        super().__init__(
            message=message,
            status_code=503
        )

class CredentialsException(BaseAPIException):
    """Exception raised for authentication failures."""
    def __init__(self, message: str = "Could not validate credentials"):
        super().__init__(
            message=message,
            status_code=401
        )