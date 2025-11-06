import asyncio
import json
from typing import Any, Dict, Optional
from confluent_kafka import Producer, KafkaError
from .KafkaSettings import KafkaSettings
from .kafkaTopics import kafkaTopics

class KafkaProducerService:
    def __init__(self, kafka_settings: KafkaSettings, logger: Any):
        self._kafka_settings = kafka_settings
        self._logger = logger

        config = {
            "bootstrap.servers": self._kafka_settings.bootstrap_servers,
            "message.timeout.ms": self._kafka_settings.message_timeout_ms,
            "request.timeout.ms": self._kafka_settings.request_timeout_ms,
            "acks": "all",
            "enable.idempotence": True,
            "max.in.flight": 5
        }

        self._producer = Producer(config)

    async def produce_async(self, topic: str, message: str, headers: Optional[Dict[str, str]] = None) -> bool:
        loop = asyncio.get_event_loop()
        future = loop.create_future()

        def delivery_report(err, msg):
            if err:
                self._logger.error(f"Error de Kafka: {err}")
                loop.call_soon_threadsafe(future.set_result, False)
            else:
                self._logger.info(f"Mensaje entregado a {msg.topic()} [{msg.partition()}] con Offset: {msg.offset()}")
                loop.call_soon_threadsafe(future.set_result, True)

        try:
            kafka_headers = [(k, v.encode("utf-8")) for k, v in headers.items()] if headers else None
            self._producer.produce(topic, value=message, headers=kafka_headers, callback=delivery_report)
            self._producer.flush()
            result = await future
            return result
        except KafkaError as ex:
            self._logger.error(f"Error al enviar mensaje a Kafka: {ex}")
            return False

    async def produce_async_generic(self, topic: str, message: Any, headers: Optional[Dict[str, str]] = None) -> bool:
        json_message = json.dumps(message, ensure_ascii=False)
        return await self.produce_async(topic, json_message, headers)

    async def produce_request_log_async(self, message: str, headers: Optional[Dict[str, str]] = None) -> bool:
        return await self.produce_async(self._kafka_settings.log_topic, message, headers)

    async def produce_error_log_async(self, message: str, headers: Optional[Dict[str, str]] = None) -> bool:
        return await self.produce_async(kafkaTopics.ErrorLogs, message, headers)

    async def produce_event_log_async(self, message: str, headers: Optional[Dict[str, str]] = None) -> bool:
        return await self.produce_async(kafkaTopics.EventLogs, message, headers)

    async def produce_event_log_object_async(self, log_entry: Any):
        json_message = json.dumps(log_entry, ensure_ascii=False)
        await self.produce_async(kafkaTopics.EventLogs, json_message)

    async def produce_log_object_async(self, topic: str, log_entry: Any):
        json_message = json.dumps(log_entry, ensure_ascii=False)
        await self.produce_async(topic, json_message)

    def close(self):
        self._producer.flush()
        self._producer = None
