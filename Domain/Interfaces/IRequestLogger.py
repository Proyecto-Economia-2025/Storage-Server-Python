from abc import ABC, abstractmethod
from Domain.Models.BaseRequest import BaseRequest


class IRequestLogger(ABC):
    @abstractmethod
    def log_request(
        self,
        request: BaseRequest,
        is_valid: bool,
        reason: str,
        flow: str
    ):
        """Registra la información de una solicitud."""
        pass
