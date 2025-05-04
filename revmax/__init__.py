"""
RevMax SDK for Python

This SDK provides a convenient way to interact with the RevMax API.

Basic usage:
```python
from revmax import RevMaxClient

# Create the client
client = RevMaxClient("your_api_key", 
    # Optional configuration
    base_url="https://api.revmax.com/v1",
    timeout=5.0,
    telemetry={
        "enabled": True,
        "handler": lambda metrics: print(metrics)
    }
)

# Connect to the API (required before using any methods)
try:
    client.connect()
    print("Connected to RevMax API")

    # Now you can use the client
    customer = client.customers.create(
        name="Example Customer",
        email="customer@example.com",
        external_id="cust-123"
    )
except Exception as e:
    print(f"Failed to connect: {e}")
"""

from .client import RevMaxClient
from .types import *
from .utils.errors import (
    RevMaxError,
    RevMaxApiError,
    RevMaxAuthenticationError,
    RevMaxRateLimitError,
    RevMaxValidationError,
    RevMaxNotFoundError,
    RevMaxInitializationError,
)

__version__ = "0.0.3-beta.1" 