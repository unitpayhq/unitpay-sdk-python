"""API client for the RevMax SDK"""

import time
import json
import requests
from typing import Dict, Any, Optional, Union, List
from requests.exceptions import RequestException, Timeout

from ..types import AuthMethod
from .logger import Logger
from .errors import (
    RevMaxApiError,
    RevMaxAuthenticationError,
    RevMaxRateLimitError,
    RevMaxValidationError,
    RevMaxNotFoundError
)


class ApiClient:
    """API client for making requests to the RevMax API"""
    
    # Default API configuration
    DEFAULT_BASE_URL = 'https://api.revmax.com/v1'
    DEFAULT_TIMEOUT = 30.0  # seconds
    DEFAULT_RETRIES = 3
    DEFAULT_RETRY_DELAY = 1000  # milliseconds
    
    def __init__(
        self, 
        auth_method: AuthMethod, 
        options: Dict[str, Any] = None,
        logger: Optional[Logger] = None
    ):
        """
        Initialize the API client
        
        Args:
            auth_method: Authentication method
            options: Client options
            logger: Logger instance
        """
        options = options or {}
        
        # Set configuration
        self.base_url = options.get('base_url', self.DEFAULT_BASE_URL)
        self.timeout = options.get('timeout', self.DEFAULT_TIMEOUT)
        self.retries = options.get('retries', self.DEFAULT_RETRIES)
        self.retry_delay = options.get('retry_delay', self.DEFAULT_RETRY_DELAY) / 1000  # Convert to seconds
        self.custom_headers = options.get('headers', {})
        
        # Set authentication and logger
        self.auth = auth_method
        self.logger = logger or Logger()
        
        # Initialize session
        self.session = requests.Session()
        
        # Telemetry data
        self._telemetry_enabled = options.get('telemetry', {}).get('enabled', False)
        self._telemetry_handler = options.get('telemetry', {}).get('handler')
        self._telemetry_stats = {
            'requests': 0,
            'errors': 0,
            'retries': 0,
            'totalTime': 0
        }
    
    def _get_full_url(self, path: str) -> str:
        """
        Get the full URL for a path
        
        Args:
            path: API path
            
        Returns:
            Full URL
        """
        # If path is a full URL, return it directly
        if path.startswith('http://') or path.startswith('https://'):
            return path
        
        # Ensure path starts with a slash
        if not path.startswith('/'):
            path = f'/{path}'
        
        return f"{self.base_url}{path}"
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get headers for a request
        
        Returns:
            Request headers
        """
        # Start with auth headers
        headers = self.auth.get_headers()
        
        # Add custom headers
        headers.update(self.custom_headers)
        
        # Add standard headers
        headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'revmax-python-sdk/0.0.3'
        })
        
        return headers
    
    def _handle_response(self, response: requests.Response) -> Any:
        """
        Handle API response
        
        Args:
            response: HTTP response
            
        Returns:
            Response data
            
        Raises:
            RevMaxApiError: If the API returns an error
        """
        status_code = response.status_code
        request_id = response.headers.get('x-request-id')
        
        # Log response info
        self.logger.debug(f'Response: {status_code}', {
            'requestId': request_id,
            'path': response.request.url,
            'method': response.request.method
        })
        
        # Handle error responses
        if status_code >= 400:
            try:
                error_data = response.json()
                error_message = error_data.get('message', 'Unknown error')
            except (json.JSONDecodeError, ValueError):
                error_message = response.text or 'Unknown error'
            
            # Map status code to specific error class
            if status_code == 401:
                raise RevMaxAuthenticationError(error_message, request_id=request_id)
            elif status_code == 404:
                raise RevMaxNotFoundError(error_message, request_id=request_id)
            elif status_code == 429:
                retry_after = response.headers.get('retry-after')
                raise RevMaxRateLimitError(error_message, retry_after, request_id=request_id)
            elif status_code == 400:
                field_errors = {}
                if isinstance(error_data, dict) and 'errors' in error_data:
                    field_errors = error_data['errors']
                raise RevMaxValidationError(error_message, field_errors, request_id=request_id)
            else:
                raise RevMaxApiError(error_message, status_code, request_id=request_id)
        
        # Parse successful response
        try:
            # Return empty dict for 204 No Content
            if status_code == 204:
                return {}
            
            return response.json()
        except (json.JSONDecodeError, ValueError):
            # If response is not JSON, return the text
            return response.text
    
    def _make_request(
        self, 
        method: str, 
        path: str, 
        data: Any = None, 
        params: Dict[str, Any] = None
    ) -> Any:
        """
        Make an HTTP request
        
        Args:
            method: HTTP method
            path: API path
            data: Request data
            params: Query parameters
            
        Returns:
            Response data
            
        Raises:
            RevMaxApiError: If the request fails
        """
        full_url = self._get_full_url(path)
        headers = self._get_headers()
        
        # Convert data to JSON if it's a dict or list
        json_data = None
        if data is not None and (isinstance(data, dict) or isinstance(data, list)):
            json_data = data
            data = None
        
        # Log request
        self.logger.debug(f'Request: {method} {path}', {
            'params': params,
            'data': data or json_data
        })
        
        # Track telemetry
        if self._telemetry_enabled:
            start_time = time.time()
            self._telemetry_stats['requests'] += 1
        
        # Make the request with retries
        retries_left = self.retries
        while True:
            try:
                response = self.session.request(
                    method=method,
                    url=full_url,
                    headers=headers,
                    json=json_data,
                    data=data,
                    params=params,
                    timeout=self.timeout
                )
                
                # Update telemetry
                if self._telemetry_enabled:
                    end_time = time.time()
                    self._telemetry_stats['totalTime'] += (end_time - start_time)
                
                # Handle the response
                return self._handle_response(response)
            
            except (RequestException, Timeout) as e:
                # Update telemetry
                if self._telemetry_enabled:
                    self._telemetry_stats['errors'] += 1
                
                # Retry on network errors
                retries_left -= 1
                
                # If we have retries left, retry after delay
                if retries_left > 0:
                    if self._telemetry_enabled:
                        self._telemetry_stats['retries'] += 1
                    
                    self.logger.warn(f'Request failed, retrying ({self.retries - retries_left}/{self.retries}): {e}')
                    time.sleep(self.retry_delay)
                    continue
                
                # No retries left, raise the error
                self.logger.error(f'Request failed: {e}')
                raise RevMaxApiError(f'Request failed: {str(e)}')
            
            except (RevMaxRateLimitError, RevMaxApiError) as e:
                # For rate limit errors, we can retry
                if isinstance(e, RevMaxRateLimitError) and retries_left > 0:
                    retries_left -= 1
                    
                    if self._telemetry_enabled:
                        self._telemetry_stats['retries'] += 1
                    
                    # Use retry-after header if available, otherwise use default delay
                    retry_delay = self.retry_delay
                    if e.retry_after:
                        try:
                            retry_delay = float(e.retry_after)
                        except (ValueError, TypeError):
                            pass
                    
                    self.logger.warn(f'Rate limit exceeded, retrying in {retry_delay}s')
                    time.sleep(retry_delay)
                    continue
                
                # Update telemetry and re-raise the error
                if self._telemetry_enabled:
                    self._telemetry_stats['errors'] += 1
                
                raise e
    
    def get(self, path: str, params: Dict[str, Any] = None) -> Any:
        """
        Make a GET request
        
        Args:
            path: API path
            params: Query parameters
            
        Returns:
            Response data
        """
        return self._make_request('GET', path, params=params)
    
    def post(self, path: str, data: Any = None, params: Dict[str, Any] = None) -> Any:
        """
        Make a POST request
        
        Args:
            path: API path
            data: Request data
            params: Query parameters
            
        Returns:
            Response data
        """
        return self._make_request('POST', path, data=data, params=params)
    
    def put(self, path: str, data: Any = None, params: Dict[str, Any] = None) -> Any:
        """
        Make a PUT request
        
        Args:
            path: API path
            data: Request data
            params: Query parameters
            
        Returns:
            Response data
        """
        return self._make_request('PUT', path, data=data, params=params)
    
    def patch(self, path: str, data: Any = None, params: Dict[str, Any] = None) -> Any:
        """
        Make a PATCH request
        
        Args:
            path: API path
            data: Request data
            params: Query parameters
            
        Returns:
            Response data
        """
        return self._make_request('PATCH', path, data=data, params=params)
    
    def delete(self, path: str, params: Dict[str, Any] = None) -> Any:
        """
        Make a DELETE request
        
        Args:
            path: API path
            params: Query parameters
            
        Returns:
            Response data
        """
        return self._make_request('DELETE', path, params=params)
    
    def get_telemetry_stats(self) -> Dict[str, Any]:
        """
        Get telemetry stats
        
        Returns:
            Telemetry stats
        """
        return dict(self._telemetry_stats)
    
    def reset_telemetry_stats(self) -> None:
        """Reset telemetry stats"""
        self._telemetry_stats = {
            'requests': 0,
            'errors': 0,
            'retries': 0,
            'totalTime': 0
        } 