from typing import Dict, Any, Optional, Union

from .types import ClientOptions, TrackEventParams, TrackEventResponse
from .utils.api import ApiClient
from .utils.logger import Logger
from .auth import create_auth
from .resources.customers import Customers
from .resources.usage import Usage
from .utils.errors import RevMaxAuthenticationError, RevMaxInitializationError
from .types import AuthMethod


class OrganizationInfo:
    """Interface for organization information"""
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.name = data.get('name')
        self._data = data
    
    def __getitem__(self, key):
        return self._data.get(key)
    
    def __contains__(self, key):
        return key in self._data


class RevMaxClient:
    """Main RevMax client class"""
    
    def __init__(self, api_key: str, **options):
        """
        Creates a new RevMax client instance without connecting
        You must call connect() before using any API methods

        Args:
            api_key: API key for authentication
            **options: Client options
        """
        self.logger = Logger(options.get('logging', {}))
        self.logger.info('Creating RevMaxClient...')

        # Create authentication method
        self.auth = create_auth(api_key)

        # Create API client
        self.api_client = ApiClient(self.auth, options, self.logger)

        # Initialize resources (they won't work until connect is called)
        self.customers = Customers(self.api_client, self.logger)
        self.usage = Usage(self.api_client, self.logger)
        
        # Organization information from API key verification
        self._org_info = None

    def connect(self) -> 'RevMaxClient':
        """
        Connect to the RevMax API and verify credentials
        This must be called once before using any API methods

        Returns:
            The client instance for chaining

        Raises:
            RevMaxAuthenticationError: If API key is invalid
            RevMaxInitializationError: For other initialization errors
        """
        try:
            self.logger.info('Connecting to RevMax API and verifying API key...')
            result = self.api_client.get('/verify')

            if not result or 'organization' not in result or 'id' not in result['organization']:
                raise RevMaxInitializationError('Unexpected response format from API key verification')

            # Set organization info
            self._org_info = OrganizationInfo(result['organization'])

            # Set auth as verified if the method exists
            if hasattr(self.auth, 'set_verified'):
                self.auth.set_verified(True)

            self.logger.info('Successfully connected to RevMax API', {
                'organizationId': self._org_info.id,
                'organizationName': self._org_info.name,
            })

            return self
        except Exception as error:
            # Handle API key verification errors
            status_code = getattr(error, 'status_code', None)
            error_message = str(error)
            request_id = getattr(error, 'request_id', 'unknown')

            self.logger.error(f'Connection failed: {error_message}', {
                'statusCode': status_code,
                'requestId': request_id,
                'error': error,
            })

            if status_code == 401:
                raise RevMaxAuthenticationError(
                    'Invalid API key. Please check your API key and try again.',
                    request_id=request_id
                )

            raise RevMaxInitializationError(f'Connection failed: {error_message}', 
                                           request_id=request_id)

    def get_organization(self) -> OrganizationInfo:
        """
        Get organization information
        
        Returns:
            Organization information from API key verification
            
        Raises:
            Exception: If organization info is not available
        """
        if not self._org_info:
            raise Exception(
                'Organization information is not available. Make sure the API key is valid and you have called connect()'
            )

        return self._org_info

    def track_event(self, params: TrackEventParams) -> TrackEventResponse:
        """
        Track event for a customer (shorthand method)
        
        Args:
            params: Event tracking parameters
            
        Returns:
            Tracked event data
        """
        return self.usage.track_event(params)

    def verify_api_key(self) -> OrganizationInfo:
        """
        Re-verify the API key
        Useful if you suspect the API key status might have changed

        Returns:
            Updated organization information
        """
        try:
            self.logger.info('Re-verifying API key')
            result = self.api_client.get('/verify')

            if not result or 'organization' not in result or 'id' not in result['organization']:
                raise RevMaxInitializationError('Unexpected response format from API key verification')

            # Update stored organization info
            self._org_info = OrganizationInfo(result['organization'])

            self.logger.info('API key verification successful', {
                'organization': result['organization'],
            })

            return self._org_info
        except Exception as error:
            # Handle API key verification errors
            status_code = getattr(error, 'status_code', None)
            error_message = str(error)
            request_id = getattr(error, 'request_id', 'unknown')

            self.logger.error(f'API key verification failed: {error_message}', {
                'statusCode': status_code,
                'requestId': request_id,
                'error': error,
            })

            if status_code == 401:
                raise RevMaxAuthenticationError(
                    'Invalid API key. Please check your API key and try again.',
                    request_id=request_id
                )

            raise error

    def get_telemetry_stats(self):
        """
        Get current telemetry statistics
        
        Returns:
            Telemetry statistics
        """
        return self.api_client.get_telemetry_stats()

    def reset_telemetry_stats(self):
        """
        Reset telemetry statistics
        """
        return self.api_client.reset_telemetry_stats() 