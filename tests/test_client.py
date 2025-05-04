import unittest
from unittest.mock import MagicMock, patch

from revmax import RevMaxClient
from revmax.utils.errors import RevMaxAuthenticationError


class TestRevMaxClient(unittest.TestCase):
    """Test cases for the RevMaxClient class"""

    def setUp(self):
        """Set up test fixtures"""
        self.api_key = "test_api_key"
        
        # Create patcher for logger to avoid actual logging
        self.logger_patcher = patch('revmax.client.Logger')
        self.mock_logger = self.logger_patcher.start()
        
        # Create patcher for ApiClient to avoid actual API calls
        self.api_client_patcher = patch('revmax.client.ApiClient')
        self.mock_api_client = self.api_client_patcher.start()
        
        # Set up a mock API client instance
        self.mock_api_client_instance = MagicMock()
        self.mock_api_client.return_value = self.mock_api_client_instance
        
        # Create the client
        self.client = RevMaxClient(self.api_key)
    
    def tearDown(self):
        """Tear down test fixtures"""
        self.logger_patcher.stop()
        self.api_client_patcher.stop()
    
    def test_init(self):
        """Test client initialization"""
        self.assertEqual(self.client.api_client, self.mock_api_client_instance)
        self.assertIsNotNone(self.client.customers)
        self.assertIsNotNone(self.client.usage)
        self.assertIsNone(self.client._org_info)
    
    def test_connect_success(self):
        """Test successful connect method"""
        # Mock successful API response
        org_response = {
            'organization': {
                'id': 'org-123',
                'name': 'Test Organization'
            }
        }
        self.client.api_client.get.return_value = org_response
        
        # Call connect
        result = self.client.connect()
        
        # Verify behavior
        self.client.api_client.get.assert_called_once_with('/verify')
        self.assertEqual(result, self.client)
        self.assertEqual(self.client._org_info.id, 'org-123')
        self.assertEqual(self.client._org_info.name, 'Test Organization')
    
    def test_connect_error(self):
        """Test connect method with error response"""
        # Mock API error
        error = Exception("API Error")
        error.status_code = 401
        error.request_id = 'req-123'
        self.client.api_client.get.side_effect = error
        
        # Call connect and expect error
        with self.assertRaises(RevMaxAuthenticationError):
            self.client.connect()
        
        # Verify behavior
        self.client.api_client.get.assert_called_once_with('/verify')
    
    def test_get_organization(self):
        """Test get_organization method"""
        # Set up org info
        self.client._org_info = MagicMock()
        self.client._org_info.id = 'org-123'
        
        # Call get_organization
        result = self.client.get_organization()
        
        # Verify result
        self.assertEqual(result, self.client._org_info)
    
    def test_track_event(self):
        """Test track_event method"""
        # Set up track_event on usage resource
        self.client.usage.track_event = MagicMock()
        self.client.usage.track_event.return_value = {'id': 'event-123'}
        
        # Call track_event
        params = {'customer_external_id': 'cust-123', 'signal_name': 'test', 'agent_id': 'agent-123', 'quantity': 1}
        result = self.client.track_event(params)
        
        # Verify behavior
        self.client.usage.track_event.assert_called_once_with(params)
        self.assertEqual(result, {'id': 'event-123'})


if __name__ == '__main__':
    unittest.main() 