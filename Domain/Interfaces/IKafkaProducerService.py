from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import asyncio

class IKafkaProducerService(ABC):
    @abstractmethod
    async def produce_async(self, topic: str, message: Any, headers: Optional[Dict[str, str]] = None) -> bool:
        """Produce a message to a Kafka topic"""
        pass

    @abstractmethod
    async def produce_request_log_async(self, message: str, headers: Optional[Dict[str, str]] = None) -> bool:
        pass

    @abstractmethod
    async def produce_error_log_async(self, message: str, headers: Optional[Dict[str, str]] = None) -> bool:
        pass

    @abstractmethod
    async def produce_event_log_async(self, message: str, headers: Optional[Dict[str, str]] = None) -> bool:
        pass

    @abstractmethod
    async def produce_event_log_object_async(self, log_entry: Any) -> None:
        pass
