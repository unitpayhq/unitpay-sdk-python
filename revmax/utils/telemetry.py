"""Telemetry utilities for the RevMax SDK"""

from typing import Dict, Any, Optional, Callable, TypedDict, Union


class TelemetryOptions(TypedDict, total=False):
    """Telemetry configuration options"""
    enabled: bool
    handler: Callable[[Dict[str, Any]], None]


class TelemetryMetrics(TypedDict):
    """Telemetry metrics data"""
    requests: int
    errors: int
    retries: int
    totalTime: float


class Telemetry:
    """Telemetry manager for RevMax SDK"""
    
    def __init__(self, options: Optional[TelemetryOptions] = None):
        """
        Initialize the telemetry manager
        
        Args:
            options: Telemetry options
        """
        options = options or {}
        self.enabled = options.get('enabled', False)
        self.handler = options.get('handler')
        
        # Initialize metrics
        self.reset_metrics()
    
    def reset_metrics(self) -> None:
        """Reset all metrics"""
        self.metrics = {
            'requests': 0,
            'errors': 0,
            'retries': 0,
            'totalTime': 0.0
        }
    
    def record_request(self, success: bool = True, duration: float = 0.0) -> None:
        """
        Record a request
        
        Args:
            success: Whether the request was successful
            duration: Request duration in seconds
        """
        if not self.enabled:
            return
        
        self.metrics['requests'] += 1
        self.metrics['totalTime'] += duration
        
        if not success:
            self.metrics['errors'] += 1
        
        # Call the handler if provided
        if self.handler:
            self.handler(dict(self.metrics))
    
    def record_retry(self) -> None:
        """Record a retry attempt"""
        if not self.enabled:
            return
        
        self.metrics['retries'] += 1
        
        # Call the handler if provided
        if self.handler:
            self.handler(dict(self.metrics))
    
    def get_metrics(self) -> TelemetryMetrics:
        """
        Get current metrics
        
        Returns:
            Current metrics
        """
        return dict(self.metrics) 