"""Customer resource for the RevMax SDK"""

from typing import Dict, Any, List, Optional

from ..utils.api import ApiClient
from ..utils.logger import Logger
from ..types import Customer, CustomerCreateParams, CustomerUpdateParams, CustomerListParams, CustomerListResponse


class Customers:
    """Customer resource"""
    
    def __init__(self, api_client: ApiClient, logger: Logger):
        """
        Initialize the customer resource
        
        Args:
            api_client: API client
            logger: Logger instance
        """
        self.api_client = api_client
        self.logger = logger
        self.base_path = '/customers'
    
    def create(self, name: str, **params) -> Customer:
        """
        Create a new customer
        
        Args:
            name: Customer name
            **params: Additional customer parameters
            
        Returns:
            Created customer
        """
        request_data: CustomerCreateParams = {'name': name, **params}
        
        # Convert external_id to camelCase for API
        if 'external_id' in request_data:
            request_data['externalId'] = request_data.pop('external_id')
        
        self.logger.info(f'Creating customer: {name}')
        return self.api_client.post(self.base_path, data=request_data)
    
    def get(self, customer_id: str) -> Customer:
        """
        Get a customer by ID
        
        Args:
            customer_id: Customer ID
            
        Returns:
            Customer data
        """
        self.logger.info(f'Getting customer: {customer_id}')
        return self.api_client.get(f'{self.base_path}/{customer_id}')
    
    def update(self, customer_id: str, **params) -> Customer:
        """
        Update a customer
        
        Args:
            customer_id: Customer ID
            **params: Customer parameters to update
            
        Returns:
            Updated customer
        """
        request_data: CustomerUpdateParams = params
        
        # Convert external_id to camelCase for API
        if 'external_id' in request_data:
            request_data['externalId'] = request_data.pop('external_id')
        
        self.logger.info(f'Updating customer: {customer_id}')
        return self.api_client.patch(f'{self.base_path}/{customer_id}', data=request_data)
    
    def delete(self, customer_id: str) -> Dict[str, Any]:
        """
        Delete a customer
        
        Args:
            customer_id: Customer ID
            
        Returns:
            Deletion result
        """
        self.logger.info(f'Deleting customer: {customer_id}')
        return self.api_client.delete(f'{self.base_path}/{customer_id}')
    
    def list(self, **params) -> CustomerListResponse:
        """
        List customers
        
        Args:
            **params: List parameters
            
        Returns:
            List of customers
        """
        request_params: CustomerListParams = params
        
        # Convert external_id to camelCase for API
        if 'external_id' in request_params:
            request_params['externalId'] = request_params.pop('external_id')
        
        self.logger.info('Listing customers')
        return self.api_client.get(self.base_path, params=request_params)
    
    def find_by_external_id(self, external_id: str) -> List[Customer]:
        """
        Find customers by external ID
        
        Args:
            external_id: External customer ID
            
        Returns:
            List of matching customers
        """
        self.logger.info(f'Finding customer by external ID: {external_id}')
        response = self.list(external_id=external_id)
        return response['data'] 