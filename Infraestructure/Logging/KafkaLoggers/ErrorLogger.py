import json
from datetime import datetime
from typing import Optional
from Domain.Interfaces.IErrorLogger import IErrorLogger
from Domain.Interfaces.IKafkaProducerService import IKafkaProducerService
from Domain.Models.BaseRequest import BaseRequest


class ErrorLogger(IErrorLogger):
    def __init__(self, kafka_producer: IKafkaProducerService, configuration: dict):
        self._kafka_producer = kafka_producer
        self._error_topic = configuration.get("Kafka:ErrorTopic", "error-logs")  # Valor por defecto

    async def log_error(
        self,
        correlation_id: str,
        service: str,
        endpoint: str,
        error_message: str,
        stack_trace: Optional[str] = None
    ):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "correlationId": correlation_id,
            "service": service,
            "endpoint": endpoint,
            "errorMessage": error_message,
            "stackTrace": stack_trace,
            "type": "Error"
        }

        try:
            # Convertimos el objeto a JSON con nombres en camelCase
            json_message = json.dumps(log_entry)

            headers = {
                "CorrelationId": correlation_id,
                "LogLevel": "Error",
                "Source": service
            }

            await self._kafka_producer.produce_error_log_async(
                json_message,
                headers=headers
            )

        except Exception as ex:
            print(f"Error enviando log de error a Kafka: {ex}")
            print(f"[{datetime.utcnow().isoformat()}] CorrelationId: {correlation_id} | Error: {error_message}")

    async def log_error_with_request(
        self,
        request: BaseRequest,
        error_message: str,
        stack_trace: Optional[str] = None
    ):
        """Sobrecarga que acepta un objeto BaseRequest."""
        await self.log_error(
            request.correlation_id,
            request.service,
            request.endpoint,
            error_message,
            stack_trace
        )
