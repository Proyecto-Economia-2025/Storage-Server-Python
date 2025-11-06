import json
from datetime import datetime
from typing import Any
from Domain.Interfaces.IEventLogger import IEventLogger
from Domain.Interfaces.IKafkaProducerService import IKafkaProducerService
from Domain.Models.BaseRequest import BaseRequest


class EventLogger(IEventLogger):
    def __init__(self, kafka_producer: IKafkaProducerService, configuration: dict):
        self._kafka_producer = kafka_producer
        self._event_topic = configuration.get("Kafka:EventTopic", "event-logs")

    async def log_event(
        self,
        correlation_id: str,
        service: str,
        endpoint: str,
        event_name: str,
        event_data: Any
    ):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "correlationId": correlation_id,
            "service": service,
            "endpoint": endpoint,
            "eventName": event_name,
            "eventData": event_data,
            "type": "Event"
        }

        try:
            headers = {
                "CorrelationId": correlation_id,
                "LogLevel": "Information",
                "Source": service
            }

            json_message = json.dumps(log_entry)
            await self._kafka_producer.produce_event_log_async(json_message, headers)
        except Exception as ex:
            print(f"Error enviando log de evento a Kafka: {ex}")
            print(f"[{datetime.utcnow().isoformat()}] CorrelationId: {correlation_id} | Event: {event_name}")

    def log_event_with_request(
        self,
        request: BaseRequest,
        event_name: str,
        event_data: Any
    ):
        """Sobrecarga que usa un objeto BaseRequest."""
    
        import asyncio
        asyncio.create_task(
            self.log_event(
                request.correlation_id,
                request.service,
                request.endpoint,
                event_name,
                event_data
            )
        )
