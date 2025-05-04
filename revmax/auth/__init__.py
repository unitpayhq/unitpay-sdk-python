"""Authentication methods for the RevMax SDK"""

from typing import Dict, Any

from ..types import AuthMethod
from .api_key import ApiKeyAuth


def create_auth(api_key: str) -> AuthMethod:
    """
    Create an authentication method from an API key
    
    Args:
        api_key: API key
        
    Returns:
        Authentication method
    """
    return ApiKeyAuth(api_key) 