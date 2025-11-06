import asyncio
from typing import Optional
from confluent_kafka.admin import AdminClient, NewTopic
from .KafkaSettings import KafkaSettings
from .KafkaProducerService import KafkaProducerService
from .kafkaTopics import kafkaTopics


class KafkaManager:
    """Manager principal para manejo de Kafka - Singleton"""
    
    _instance: Optional['KafkaManager'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        # Evitar re-inicialización del singleton
        if hasattr(self, '_initialized'):
            return
            
        self.kafka_producer: Optional[KafkaProducerService] = None
        self._is_connected = False
        self._kafka_settings: Optional[KafkaSettings] = None
        self._logger = None
        self._initialized = True
    
    def set_logger(self, logger):
        """Configura el logger a usar"""
        self._logger = logger
    
    async def initialize(self, kafka_config) -> bool:
        """Inicializa la conexión a Kafka"""
        try:
            if self._logger:
                self._logger.info("Inicializando conexión a Kafka...")
                self._logger.info(f"Kafka Bootstrap Servers: {kafka_config.bootstrap_servers}")
            
            # Verificar conexión a Kafka
            if not await self._test_kafka_connection(kafka_config.bootstrap_servers):
                if self._logger:
                    self._logger.error("No se pudo conectar a Kafka")
                return False
            
            # Crear topics si no existen
            await self._create_topics(kafka_config.bootstrap_servers)
            
            # Configurar KafkaSettings
            self._kafka_settings = KafkaSettings(
                bootstrap_servers=kafka_config.bootstrap_servers,
                log_topic=kafka_config.request_topic,
                consumer_group=kafka_config.consumer_group,
                message_timeout_ms=kafka_config.message_timeout_ms,
                request_timeout_ms=kafka_config.request_timeout_ms,
                auto_offset_reset=kafka_config.auto_offset_reset,
                enable_auto_commit=kafka_config.enable_auto_commit
            )
            
            # Inicializar KafkaProducerService
            self.kafka_producer = KafkaProducerService(self._kafka_settings, self._logger)
            
            self._is_connected = True
            if self._logger:
                self._logger.info("Kafka inicializado exitosamente")
            
            return True
            
        except Exception as e:
            if self._logger:
                self._logger.error(f"Error inicializando Kafka: {str(e)}")
            return False
    
    async def _test_kafka_connection(self, bootstrap_servers: str) -> bool:
        """Prueba la conexión a Kafka"""
        try:
            admin_client = AdminClient({
                'bootstrap.servers': bootstrap_servers,
                'socket.timeout.ms': 3000
            })
            
            # Intentar obtener metadata del cluster
            metadata = admin_client.list_topics(timeout=3)
            if self._logger:
                self._logger.info(f"Conectado a Kafka. Topics disponibles: {len(metadata.topics)}")
            return True
            
        except Exception as e:
            if self._logger:
                self._logger.error(f"Error probando conexión a Kafka: {str(e)}")
            return False
    
    async def _create_topics(self, bootstrap_servers: str):
        """Crea los topics necesarios si no existen"""
        try:
            admin_client = AdminClient({
                'bootstrap.servers': bootstrap_servers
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
                if self._logger:
                    self._logger.info(f"Creando topics: {[t.topic for t in topics_to_create]}")
                fs = admin_client.create_topics(topics_to_create)
                
                # Esperar a que se completen las operaciones
                for topic, future in fs.items():
                    try:
                        future.result()
                        if self._logger:
                            self._logger.info(f"Topic '{topic}' creado exitosamente")
                    except Exception as e:
                        if self._logger:
                            self._logger.error(f"Error creando topic '{topic}': {e}")
            else:
                if self._logger:
                    self._logger.info("Todos los topics requeridos ya existen")
                
        except Exception as e:
            if self._logger:
                self._logger.error(f"Error creando topics: {str(e)}")
    
    def is_connected(self) -> bool:
        """Verifica si Kafka está conectado"""
        return self._is_connected
    
    def get_producer(self) -> Optional[KafkaProducerService]:
        """Obtiene el productor de Kafka"""
        return self.kafka_producer
    
    def get_settings(self) -> Optional[KafkaSettings]:
        """Obtiene la configuración de Kafka"""
        return self._kafka_settings
    
    async def shutdown(self):
        """Cierra las conexiones de Kafka"""
        try:
            if self.kafka_producer:
                self.kafka_producer.close()
                if self._logger:
                    self._logger.info("Kafka desconectado correctamente")
                    
            self._is_connected = False
                
        except Exception as e:
            if self._logger:
                self._logger.error(f"Error cerrando Kafka: {str(e)}")


# Instancia global del manager
kafka_manager = KafkaManager()