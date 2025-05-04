"""API key authentication for the RevMax SDK"""

from typing import Dict

from ..types import AuthMethod


class ApiKeyAuth(AuthMethod):
    """Authentication using an API key"""
    
    def __init__(self, api_key: str):
        """
        Initialize API key authentication
        
        Args:
            api_key: API key
        """
        self.api_key = api_key
        self._verified = False
        
        # Validate the API key format
        if not api_key or not isinstance(api_key, str) or len(api_key.strip()) == 0:
            raise ValueError("API key is required")
    
    def get_headers(self) -> Dict[str, str]:
        """
        Get headers for authentication
        
        Returns:
            Authentication headers
        """
        return {
            'X-API-Key': self.api_key
        }
    
    def set_verified(self, status: bool) -> None:
        """
        Set verification status
        
        Args:
            status: Verification status
        """
        self._verified = status
    
    def is_verified(self) -> bool:
        """
        Get verification status
        
        Returns:
            Whether the API key has been verified
        """
        return self._verified 