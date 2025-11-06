import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class KafkaConfig:
    """Configuración para Kafka"""
    bootstrap_servers: str = "localhost:9092"
    request_topic: str = "request-logs"
    error_topic: str = "error-logs"
    event_topic: str = "event-logs"
    consumer_group: str = "storage-server-group"
    message_timeout_ms: int = 5000
    request_timeout_ms: int = 3000
    auto_offset_reset: str = "earliest"
    enable_auto_commit: bool = False


@dataclass
class LoggingConfig:
    """Configuración para logging"""
    log_level: str = "INFO"
    log_format: str = "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level} | {name}:{function}:{line} | {message}"
    log_file_path: Optional[str] = "logs/storage-server.log"
    max_log_file_size: str = "10 MB"
    log_retention: int = 5


@dataclass
class AppConfig:
    """Configuración principal de la aplicación"""
    service_name: str = "storage-server"
    version: str = "1.0.0"
    upload_dir: str = "Data_temp_uploads"
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False


class Config:
    """Clase principal de configuración"""
    
    def __init__(self):
        self.kafka = KafkaConfig(
            bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
            request_topic=os.getenv("KAFKA_REQUEST_TOPIC", "request-logs"),
            error_topic=os.getenv("KAFKA_ERROR_TOPIC", "error-logs"),
            event_topic=os.getenv("KAFKA_EVENT_TOPIC", "event-logs"),
            consumer_group=os.getenv("KAFKA_CONSUMER_GROUP", "storage-server-group")
        )
        
        self.logging = LoggingConfig(
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file_path=os.getenv("LOG_FILE_PATH", "logs/storage-server.log")
        )
        
        self.app = AppConfig(
            service_name=os.getenv("SERVICE_NAME", "storage-server"),
            upload_dir=os.getenv("UPLOAD_DIR", "Data_temp_uploads"),
            host=os.getenv("HOST", "0.0.0.0"),
            port=int(os.getenv("PORT", "5000")),
            debug=os.getenv("DEBUG", "False").lower() == "true"
        )


# Instancia global de configuración
config = Config()