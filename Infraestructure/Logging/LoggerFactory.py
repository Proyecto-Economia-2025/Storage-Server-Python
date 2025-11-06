from typing import Optional, Dict, Any
from .LoggingConfig import logging_config
from .KafkaLoggers.ErrorLogger import ErrorLogger
from .KafkaLoggers.EventLogger import EventLogger
from .KafkaLoggers.RequestLogger import RequestLogger
from ..Messaging.KafkaManager import kafka_manager


class LoggerFactory:
    """Factory para creaci\u00f3n y manejo centralizado de loggers"""
    
    _instance: Optional['LoggerFactory'] = None
    _loggers_initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
            
        self._standard_logger = None
        self._error_logger: Optional[ErrorLogger] = None
        self._event_logger: Optional[EventLogger] = None
        self._request_logger: Optional[RequestLogger] = None
        self._initialized = True
    
    def initialize_standard_logging(self, logging_config_obj):
        \"\"\"Inicializa el logging est\u00e1ndar (Loguru)\"\"\"\n        if not logging_config.is_configured():\n            self._standard_logger = logging_config.setup_logging(logging_config_obj)\n            return self._standard_logger\n        else:\n            self._standard_logger = logging_config.get_logger()\n            return self._standard_logger\n    \n    def initialize_kafka_loggers(self, kafka_config: Dict[str, Any]):\n        \"\"\"Inicializa los loggers de Kafka\"\"\"\n        if self._loggers_initialized:\n            return\n            \n        kafka_producer = kafka_manager.get_producer()\n        if kafka_producer is None:\n            if self._standard_logger:\n                self._standard_logger.warning(\"Kafka no est\u00e1 disponible. Los loggers de Kafka no ser\u00e1n inicializados.\")\n            return\n        \n        # Configuraci\u00f3n para loggers de Kafka\n        logger_config = {\n            \"Kafka:ErrorTopic\": kafka_config.get(\"error_topic\", \"error-logs\"),\n            \"Kafka:EventTopic\": kafka_config.get(\"event_topic\", \"event-logs\"),\n            \"Kafka:LogTopic\": kafka_config.get(\"request_topic\", \"request-logs\")\n        }\n        \n        # Inicializar loggers\n        self._error_logger = ErrorLogger(kafka_producer, logger_config)\n        self._event_logger = EventLogger(kafka_producer, logger_config)\n        self._request_logger = RequestLogger(kafka_producer, logger_config)\n        \n        self._loggers_initialized = True\n        \n        if self._standard_logger:\n            self._standard_logger.info(\"Loggers de Kafka inicializados exitosamente\")\n    \n    def get_standard_logger(self):\n        \"\"\"Obtiene el logger est\u00e1ndar (Loguru)\"\"\"\n        if self._standard_logger is None:\n            self._standard_logger = logging_config.get_logger()\n        return self._standard_logger\n    \n    def get_error_logger(self) -> Optional[ErrorLogger]:\n        \"\"\"Obtiene el logger de errores de Kafka\"\"\"\n        return self._error_logger\n    \n    def get_event_logger(self) -> Optional[EventLogger]:\n        \"\"\"Obtiene el logger de eventos de Kafka\"\"\"\n        return self._event_logger\n    \n    def get_request_logger(self) -> Optional[RequestLogger]:\n        \"\"\"Obtiene el logger de requests de Kafka\"\"\"\n        return self._request_logger\n    \n    def are_kafka_loggers_available(self) -> bool:\n        \"\"\"Verifica si los loggers de Kafka est\u00e1n disponibles\"\"\"\n        return (\n            self._loggers_initialized and \n            self._error_logger is not None and \n            self._event_logger is not None and \n            self._request_logger is not None\n        )\n    \n    def is_kafka_connected(self) -> bool:\n        \"\"\"Verifica si Kafka est\u00e1 conectado\"\"\"\n        return kafka_manager.is_connected()\n\n\n# Instancia global del factory\nlogger_factory = LoggerFactory()