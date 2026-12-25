"""Custom domain exceptions for InvariantX."""


class InvariantXError(Exception):
    """Base exception for InvariantX domain errors."""

    def __init__(self, message: str, status_code: int = 500, detail: str | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.detail = detail or message


class InputValidationError(InvariantXError):
    """Raised when submitted code, filename, or requirements fail validation."""

    def __init__(self, message: str, detail: str | None = None):
        super().__init__(message=message, status_code=422, detail=detail)


class ResourceNotFoundError(InvariantXError):
    """Raised when a requested review or example does not exist."""

    def __init__(self, message: str, detail: str | None = None):
        super().__init__(message=message, status_code=404, detail=detail)


class LLMProviderError(InvariantXError):
    """Raised when the local LLM provider fails or returns invalid output."""

    def __init__(self, message: str, detail: str | None = None):
        super().__init__(message=message, status_code=503, detail=detail)
