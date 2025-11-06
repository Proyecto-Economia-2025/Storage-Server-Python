from abc import ABC, abstractmethod
from typing import Optional
from Domain.Models.BaseRequest import BaseRequest 

class IErrorLogger(ABC):
    @abstractmethod
    async def log_error(
        self,
        correlation_id: str,
        service: str,
        endpoint: str,
        error_message: str,
        stack_trace: Optional[str] = None
    ):
        """Registra un error con parámetros individuales."""
        pass

    @abstractmethod
    async def log_error_with_request(
        self,
        request: BaseRequest,
        error_message: str,
        stack_trace: Optional[str] = None
    ):
        """Registra un error usando un objeto BaseRequest."""
        pass
