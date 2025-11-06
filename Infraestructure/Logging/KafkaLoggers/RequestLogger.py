import asyncio
from datetime import datetime
from typing import Any
from Domain.Interfaces.IRequestLogger import IRequestLogger
from Domain.Interfaces.IKafkaProducerService import IKafkaProducerService
from Domain.Models.BaseRequest import BaseRequest


class RequestLogger(IRequestLogger):
    def __init__(self, kafka_producer: IKafkaProducerService, configuration: dict):
        self._kafka_producer = kafka_producer
        self._log_topic = configuration.get("Kafka:LogTopic", "RequestLogs")

    async def log_request_async(
        self,
        request: BaseRequest,
        is_valid: bool,
        reason: str,
        flow: str
    ):
        status = "VÁLIDA" if is_valid else "BLOQUEADA"

        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "correlationId": request.correlation_id,
            "service": request.service,
            "endpoint": request.endpoint,
            "status": status,
            "reason": reason,
            "validationFlow": flow,
            "serverHost": request.server_host,
            "executionTimeMs": request.execution_time_ms,
            "isSuccess": request.success
        }

        try:
            headers = {
                "CorrelationId": request.correlation_id,
                "LogLevel": "Information" if is_valid else "Warning",
                "Source": request.service
            }

            await self._kafka_producer.produce_async_generic(self._log_topic, log_entry, headers)
        except Exception as ex:
            print(f"Error enviando log de request a Kafka: {ex}")
            print(f"[{datetime.utcnow().isoformat()}] CorrelationId: {request.correlation_id} | Status: {status} | Motivo: {reason}")
            print("===== Flujo de validación =====")
            print(flow)
            print("================================")

    def log_request(
        self,
        request: BaseRequest,
        is_valid: bool,
        reason: str,
        flow: str
    ):
        """Método que simula async void, ejecutando en tarea separada."""
        asyncio.create_task(
            self.log_request_async(request, is_valid, reason, flow)
        )
