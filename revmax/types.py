from typing import Dict, Any, Union, List, Optional, Callable, TypedDict

from datetime import datetime

# Import telemetry options
from .utils.telemetry import TelemetryOptions


class LoggingOptions(TypedDict, total=False):
    """Logging configuration options"""
    enabled: bool
    level: str
    handler: Callable


class ClientOptions(TypedDict, total=False):
    """Client configuration options"""
    base_url: str
    timeout: float
    retries: int
    retry_delay: int
    headers: Dict[str, str]
    logging: LoggingOptions
    telemetry: TelemetryOptions


# Auth method protocol
class AuthMethod:
    """Authentication method interface"""
    def get_headers(self) -> Dict[str, str]:
        """Get headers for authentication"""
        raise NotImplementedError
    
    def set_verified(self, status: bool) -> None:
        """Set verification status"""
        pass
    
    def is_verified(self) -> bool:
        """Get verification status"""
        return False


class UsageRecord(TypedDict):
    """Single usage record parameters"""
    customer_external_id: str
    agent_id: str
    signal_name: str
    quantity: int
    usage_date: Optional[Union[str, datetime]]
    metadata: Optional[Dict[str, Any]]


class BatchRecords(TypedDict):
    """Batch usage records"""
    records: List[UsageRecord]


# Union type for tracking event parameters
TrackEventParams = Union[UsageRecord, BatchRecords]


class SingleEventResponse(TypedDict):
    """Response for a single usage record"""
    id: str
    success: bool


class BatchEventResult(TypedDict, total=False):
    """Result for a single record in a batch"""
    success: bool
    response_data: Optional[SingleEventResponse]
    error: Optional[str]
    original_data: Optional[Dict[str, Any]]


class BatchEventResponse(TypedDict):
    """Response for batch usage recording"""
    success: bool
    total_records: int
    success_count: int
    failure_count: int
    results: List[BatchEventResult]


# Union type for tracking event response
TrackEventResponse = Union[SingleEventResponse, BatchEventResponse]


class Customer(TypedDict):
    """Customer object"""
    id: str
    name: str
    email: Optional[str]
    external_id: Optional[str]
    created_at: str
    updated_at: str


class CustomerCreateParams(TypedDict, total=False):
    """Parameters for creating a customer"""
    name: str
    email: Optional[str]
    external_id: Optional[str]
    metadata: Optional[Dict[str, Any]]


class CustomerUpdateParams(TypedDict, total=False):
    """Parameters for updating a customer"""
    name: Optional[str]
    email: Optional[str]
    external_id: Optional[str]
    metadata: Optional[Dict[str, Any]]


class CustomerListParams(TypedDict, total=False):
    """Parameters for listing customers"""
    page: Optional[int]
    limit: Optional[int]
    external_id: Optional[str]
    email: Optional[str]
    query: Optional[str]


class CustomerListResponse(TypedDict):
    """Response for listing customers"""
    data: List[Customer]
    total_results: int
    page: int
    limit: int
    has_more: bool 