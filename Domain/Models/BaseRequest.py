from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class BaseRequest:
    correlation_id: str
    service: str
    endpoint: str
    timestamp: datetime
    success: Optional[bool] = None
    execution_time_ms: int = 0
    server_host: str = ""
