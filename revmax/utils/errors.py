"""Error classes for the RevMax SDK"""

from typing import Dict, Any, Optional


class RevMaxError(Exception):
    """Base error class for all RevMax errors"""
    
    def __init__(self, message: str, **kwargs):
        """
        Initialize the error
        
        Args:
            message: Error message
            **kwargs: Additional error data
        """
        self.message = message
        self.request_id = kwargs.get('request_id')
        self.error_data = kwargs
        super().__init__(message)
    
    def __str__(self) -> str:
        """String representation of the error"""
        base = self.message
        if self.request_id:
            base += f" (Request ID: {self.request_id})"
        return base


class RevMaxApiError(RevMaxError):
    """Error thrown when the API returns an error response"""
    
    def __init__(self, message: str, status_code: int = None, **kwargs):
        """
        Initialize the API error
        
        Args:
            message: Error message
            status_code: HTTP status code
            **kwargs: Additional error data
        """
        self.status_code = status_code
        super().__init__(message, **kwargs)
    
    def __str__(self) -> str:
        """String representation of the error"""
        base = super().__str__()
        if self.status_code is not None:
            base = f"[{self.status_code}] {base}"
        return base


class RevMaxAuthenticationError(RevMaxApiError):
    """Error thrown when authentication fails"""
    
    def __init__(self, message: str = "Authentication failed", **kwargs):
        """
        Initialize the authentication error
        
        Args:
            message: Error message
            **kwargs: Additional error data
        """
        super().__init__(message, status_code=401, **kwargs)


class RevMaxRateLimitError(RevMaxApiError):
    """Error thrown when rate limit is exceeded"""
    
    def __init__(
        self, 
        message: str = "Rate limit exceeded", 
        retry_after: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize the rate limit error
        
        Args:
            message: Error message
            retry_after: Time to wait before retrying
            **kwargs: Additional error data
        """
        self.retry_after = retry_after
        super().__init__(message, status_code=429, **kwargs)
    
    def __str__(self) -> str:
        """String representation of the error"""
        base = super().__str__()
        if self.retry_after:
            base += f" (Retry after: {self.retry_after})"
        return base


class RevMaxValidationError(RevMaxApiError):
    """Error thrown when validation fails"""
    
    def __init__(
        self, 
        message: str = "Validation failed", 
        field_errors: Optional[Dict[str, str]] = None,
        **kwargs
    ):
        """
        Initialize the validation error
        
        Args:
            message: Error message
            field_errors: Dictionary of field errors
            **kwargs: Additional error data
        """
        self.field_errors = field_errors or {}
        super().__init__(message, status_code=400, **kwargs)
    
    def __str__(self) -> str:
        """String representation of the error"""
        base = super().__str__()
        if self.field_errors:
            base += f" - Field errors: {self.field_errors}"
        return base


class RevMaxNotFoundError(RevMaxApiError):
    """Error thrown when a resource is not found"""
    
    def __init__(
        self,
        message: str = "Resource not found",
        resource: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize the not found error
        
        Args:
            message: Error message
            resource: Resource type that was not found
            **kwargs: Additional error data
        """
        self.resource = resource
        super().__init__(message, status_code=404, **kwargs)
    
    def __str__(self) -> str:
        """String representation of the error"""
        base = super().__str__()
        if self.resource:
            base += f" (Resource: {self.resource})"
        return base


class RevMaxInitializationError(RevMaxError):
    """Error thrown when the SDK fails to initialize"""
    
    def __init__(self, message: str = "Failed to initialize SDK", **kwargs):
        """
        Initialize the initialization error
        
        Args:
            message: Error message
            **kwargs: Additional error data
        """
        super().__init__(message, **kwargs) 