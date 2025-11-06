import asyncio
from typing import Optional
from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic
from logging_config import get_logger
from config import config
from Infraestructure.Messaging.KafkaSettings import KafkaSettings
from Infraestructure.Messaging.KafkaProducerService import KafkaProducerService
from Infraestructure.Messaging.kafkaTopics import kafkaTopics
from Infraestructure.Logging.KafkaLoggers.ErrorLogger import ErrorLogger
from Infraestructure.Logging.KafkaLoggers.EventLogger import EventLogger
from Infraestructure.Logging.KafkaLoggers.RequestLogger import RequestLogger



class KafkaService:
    """Servicio principal para manejo de Kafka"""
    
    def __init__(self):
        self.logger = get_logger()
        self.kafka_producer: Optional[KafkaProducerService] = None
        self.error_logger: Optional[ErrorLogger] = None
        self.event_logger: Optional[EventLogger] = None
        self.request_logger: Optional[RequestLogger] = None
        self._is_connected = False
    
    async def initialize(self) -> bool:
        """Inicializa la conexión a Kafka y crea los servicios de logging"""
        try:
            self.logger.info("Inicializando conexión a Kafka...")
            self.logger.info(f"Kafka Bootstrap Servers: {config.kafka.bootstrap_servers}")
            
            # Verificar conexión a Kafka
            if not await self._test_kafka_connection():
                self.logger.error("No se pudo conectar a Kafka")
                return False
            
            # Crear topics si no existen
            await self._create_topics()
            
            # Configurar KafkaSettings
            kafka_settings = KafkaSettings(
                bootstrap_servers=config.kafka.bootstrap_servers,
                log_topic=config.kafka.request_topic,
                consumer_group=config.kafka.consumer_group,
                message_timeout_ms=config.kafka.message_timeout_ms,
                request_timeout_ms=config.kafka.request_timeout_ms,
                auto_offset_reset=config.kafka.auto_offset_reset,
                enable_auto_commit=config.kafka.enable_auto_commit
            )
            
            # Inicializar KafkaProducerService
            self.kafka_producer = KafkaProducerService(kafka_settings, self.logger)
            
            # Configuración para loggers
            logger_config = {
                "Kafka:ErrorTopic": config.kafka.error_topic,
                "Kafka:EventTopic": config.kafka.event_topic,
                "Kafka:LogTopic": config.kafka.request_topic
            }
            
            # Inicializar loggers
            self.error_logger = ErrorLogger(self.kafka_producer, logger_config)
            self.event_logger = EventLogger(self.kafka_producer, logger_config)
            self.request_logger = RequestLogger(self.kafka_producer, logger_config)
            
            self._is_connected = True
            self.logger.info("Kafka inicializado exitosamente")
            
            # Log de evento de inicio
            await self.event_logger.log_event(
                correlation_id="system-startup",
                service=config.app.service_name,
                endpoint="startup",
                event_name="kafka_initialized",
                event_data={"bootstrap_servers": config.kafka.bootstrap_servers}
            )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error inicializando Kafka: {str(e)}")
            return False
    
    async def _test_kafka_connection(self) -> bool:
        """Prueba la conexión a Kafka"""
        try:
            admin_client = AdminClient({
                'bootstrap.servers': config.kafka.bootstrap_servers,
                'socket.timeout.ms': 3000
            })
            
            # Intentar obtener metadata del cluster
            metadata = admin_client.list_topics(timeout=3)
            self.logger.info(f"Conectado a Kafka. Topics disponibles: {len(metadata.topics)}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error probando conexión a Kafka: {str(e)}")
            return False
    
    async def _create_topics(self):
        """Crea los topics necesarios si no existen"""
        try:
            admin_client = AdminClient({
                'bootstrap.servers': config.kafka.bootstrap_servers
            })
            
            # Topics requeridos
            required_topics = [
                kafkaTopics.RequestLogs,
                kafkaTopics.ErrorLogs,
                kafkaTopics.EventLogs
            ]
            
            # Obtener topics existentes
            metadata = admin_client.list_topics(timeout=5)
            existing_topics = set(metadata.topics.keys())
            
            # Crear topics que no existen
            topics_to_create = []
            for topic in required_topics:
                if topic not in existing_topics:
                    topics_to_create.append(
                        NewTopic(
                            topic=topic,
                            num_partitions=1,
                            replication_factor=1
                        )
                    )
            
            if topics_to_create:
                self.logger.info(f"Creando topics: {[t.topic for t in topics_to_create]}")
                fs = admin_client.create_topics(topics_to_create)
                
                # Esperar a que se completen las operaciones
                for topic, future in fs.items():
                    try:
                        future.result()
                        self.logger.info(f"Topic '{topic}' creado exitosamente")
                    except Exception as e:
                        self.logger.error(f"Error creando topic '{topic}': {e}")
            else:
                self.logger.info("Todos los topics requeridos ya existen")
                
        except Exception as e:
            self.logger.error(f"Error creando topics: {str(e)}")
    
    def is_connected(self) -> bool:
        """Verifica si Kafka está conectado"""
        return self._is_connected
    
    def get_kafka_producer(self) -> Optional[KafkaProducerService]:
        """Obtiene el productor de Kafka"""
        return self.kafka_producer
    
    def get_error_logger(self) -> Optional[ErrorLogger]:
        """Obtiene el logger de errores"""
        return self.error_logger
    
    def get_event_logger(self) -> Optional[EventLogger]:
        """Obtiene el logger de eventos"""
        return self.event_logger
    
    def get_request_logger(self) -> Optional[RequestLogger]:
        """Obtiene el logger de requests"""
        return self.request_logger
    
    async def shutdown(self):
        """Cierra las conexiones de Kafka"""
        try:
            if self.kafka_producer:
                # Log de evento de cierre
                if self.event_logger:
                    await self.event_logger.log_event(
                        correlation_id="system-shutdown",
                        service=config.app.service_name,
                        endpoint="shutdown",
                        event_name="kafka_shutdown",
                        event_data={}
                    )
                
                self.kafka_producer.close()
                self.logger.info("Kafka desconectado correctamente")
                
        except Exception as e:
            self.logger.error(f"Error cerrando Kafka: {str(e)}")


# Instancia global del servicio Kafka
kafka_service = KafkaService()