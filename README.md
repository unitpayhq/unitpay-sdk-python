# RevMax Python SDK

Official Python SDK for RevMax - billing, customer management, and usage tracking.

## Installation

```bash
pip install revmax-agent-sdk
```

## Basic Usage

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

    print(f"Created customer: {customer['id']}")

    # Track a usage event
    event = client.track_event({
        "customer_external_id": "cust-123",
        "agent_id": "agent-456",
        "signal_name": "api_calls",
        "quantity": 1
    })

    print(f"Tracked event: {event['id']}")

except Exception as e:
    print(f"Failed to connect: {e}")
```

## Configuration Options

When initializing the client, you can provide the following options:

```python
client = RevMaxClient("your_api_key",
    # Base URL for API requests
    base_url="https://api.revmax.com/v1",

    # Request timeout in seconds
    timeout=5.0,

    # Number of retry attempts for failed requests
    retries=3,

    # Delay between retry attempts in milliseconds
    retry_delay=1000,

    # Custom headers to include in all requests
    headers={
        "X-Custom-Header": "value"
    },

    # Logging configuration
    logging={
        "enabled": True,
        "level": "info",  # debug, info, warn, error
        "handler": custom_log_handler
    },

    # Telemetry configuration
    telemetry={
        "enabled": True,
        "handler": custom_telemetry_handler
    }
)
```

## Customer Management

### Create a Customer

```python
customer = client.customers.create(
    name="Example Customer",
    email="customer@example.com",
    external_id="cust-123",
    metadata={
        "plan": "enterprise",
        "region": "us-west"
    }
)
```

### Get a Customer

```python
customer = client.customers.get("customer_id")
```

### Update a Customer

```python
customer = client.customers.update("customer_id",
    name="Updated Customer Name",
    email="updated@example.com"
)
```

### List Customers

```python
customers = client.customers.list(
    page=1,
    limit=10,
    query="example"
)
```

### Find Customer by External ID

```python
customers = client.customers.find_by_external_id("ext-123")
```

## Usage Tracking

### Track a Single Event

```python
event = client.track_event({
    "customer_external_id": "cust-123",
    "agent_id": "agent-456",
    "signal_name": "api_calls",
    "quantity": 1,
    "usage_date": "2023-06-15T12:00:00Z",  # Optional ISO timestamp
    "metadata": {  # Optional
        "endpoint": "/users",
        "method": "GET"
    }
})
```

### Track Multiple Events (Batch)

```python
events = client.track_event({
    "records": [
        {
            "customer_external_id": "cust-123",
            "agent_id": "agent-456",
            "signal_name": "api_calls",
            "quantity": 1
        },
        {
            "customer_external_id": "cust-789",
            "agent_id": "agent-101",
            "signal_name": "storage",
            "quantity": 512
        }
    ]
})
```

## Organization Information

```python
# Get information about your organization
org = client.get_organization()
print(f"Organization: {org.name} ({org.id})")
```

## Error Handling

```python
from revmax import (
    RevMaxError,
    RevMaxApiError,
    RevMaxAuthenticationError,
    RevMaxRateLimitError,
    RevMaxValidationError,
    RevMaxNotFoundError
)

try:
    # API call that might fail
    client.customers.get("non-existent-id")
except RevMaxNotFoundError as e:
    print(f"Customer not found: {e}")
except RevMaxAuthenticationError as e:
    print(f"Authentication error: {e}")
except RevMaxRateLimitError as e:
    print(f"Rate limit exceeded: {e}, retry after: {e.retry_after}")
except RevMaxValidationError as e:
    print(f"Validation error: {e}, field errors: {e.field_errors}")
except RevMaxApiError as e:
    print(f"API error ({e.status_code}): {e}")
except RevMaxError as e:
    print(f"SDK error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## License

MIT
