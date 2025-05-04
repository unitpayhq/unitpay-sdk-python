"""Usage resource for the RevMax SDK"""

from typing import Dict, Any, List, Optional, Union, cast
from datetime import datetime

from ..utils.api import ApiClient
from ..utils.logger import Logger
from ..types import UsageRecord, TrackEventParams, TrackEventResponse, BatchRecords


class Usage:
    """Usage resource"""
    
    def __init__(self, api_client: ApiClient, logger: Logger):
        """
        Initialize the usage resource
        
        Args:
            api_client: API client
            logger: Logger instance
        """
        self.api_client = api_client
        self.logger = logger
        self.base_path = '/usage'
    
    def track_event(self, params: TrackEventParams) -> TrackEventResponse:
        """
        Track a usage event
        
        Args:
            params: Event parameters, either a single event or batch
            
        Returns:
            Event tracking response
        """
        is_batch = isinstance(params, dict) and 'records' in params
        
        # Process request data
        request_data = self._prepare_track_event_data(params)
        
        # Log tracking
        if is_batch:
            batch_params = cast(BatchRecords, params)
            record_count = len(batch_params['records'])
            self.logger.info(f'Tracking batch of {record_count} usage events')
        else:
            single_params = cast(UsageRecord, params)
            self.logger.info(
                f'Tracking usage event: {single_params["signal_name"]} '
                f'for customer {single_params["customer_external_id"]}'
            )
        
        # Make the API request
        endpoint = f'{self.base_path}/track-event' if not is_batch else f'{self.base_path}/track-events'
        return self.api_client.post(endpoint, data=request_data)
    
    def _prepare_track_event_data(self, params: TrackEventParams) -> Dict[str, Any]:
        """
        Prepare track event data for API request
        
        Args:
            params: Event parameters
            
        Returns:
            Prepared request data
        """
        if isinstance(params, dict) and 'records' in params:
            # Handle batch records
            batch_params = cast(BatchRecords, params)
            return {
                'records': [self._prepare_single_record(record) for record in batch_params['records']]
            }
        else:
            # Handle single record
            return self._prepare_single_record(cast(UsageRecord, params))
    
    def _prepare_single_record(self, record: UsageRecord) -> Dict[str, Any]:
        """
        Prepare a single record for API request
        
        Args:
            record: Usage record
            
        Returns:
            Prepared record data
        """
        # Create a new dict to avoid modifying the original
        prepared = {}
        
        # Convert snake_case to camelCase for API
        if 'customer_external_id' in record:
            prepared['customerExternalId'] = record['customer_external_id']
        
        if 'agent_id' in record:
            prepared['agentId'] = record['agent_id']
        
        if 'signal_name' in record:
            prepared['signalName'] = record['signal_name']
        
        if 'quantity' in record:
            prepared['quantity'] = record['quantity']
        
        # Format date if provided
        if 'usage_date' in record and record['usage_date'] is not None:
            if isinstance(record['usage_date'], datetime):
                prepared['usageDate'] = record['usage_date'].isoformat()
            else:
                prepared['usageDate'] = record['usage_date']
        
        # Copy metadata if provided
        if 'metadata' in record and record['metadata'] is not None:
            prepared['metadata'] = record['metadata']
        
        return prepared 