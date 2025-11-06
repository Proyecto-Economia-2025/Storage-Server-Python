from abc import ABC, abstractmethod
from typing import Any
from Domain.Models.BaseRequest import BaseRequest  # Import correcto según tu estructura

class IEventLogger(ABC):
    @abstractmethod
    def log_event(
        self,
        correlation_id: str,
        service: str,
        endpoint: str,
        event_name: str,
        event_data: Any
    ):
        """Registra un evento usando parámetros individuales."""
        pass

    @abstractmethod
    def log_event_with_request(
        self,
        request: BaseRequest,
        event_name: str,
        event_data: Any
    ):
        """Registra un evento usando un objeto BaseRequest."""
        pass
