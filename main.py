import asyncio
import signal
import sys
from Presentation.controller import app
from kafka_service import kafka_service
from logging_config import get_logger
from config import config


async def startup():
    """Inicialización de la aplicación"""
    logger = get_logger()
    logger.info(f"Iniciando {config.app.service_name} v{config.app.version}")
    
    # Inicializar Kafka
    kafka_initialized = await kafka_service.initialize()
    
    if not kafka_initialized:
        logger.warning("La aplicación continuará sin Kafka")
    
    return kafka_initialized


async def shutdown():
    """Limpieza al cerrar la aplicación"""
    logger = get_logger()
    logger.info("Cerrando aplicación...")
    
    # Cerrar Kafka
    await kafka_service.shutdown()
    
    logger.info("Aplicación cerrada correctamente")


def signal_handler(signum, frame):
    """Maneja las señales del sistema para cierre limpio"""
    print("\nRecibida señal de cierre. Cerrando aplicación...")
    asyncio.create_task(shutdown())
    sys.exit(0)


if __name__ == '__main__':
    # Configurar manejo de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Inicializar aplicación
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        # Ejecutar startup
        loop.run_until_complete(startup())
        
        # Ejecutar Flask app
        app.run(
            host=config.app.host,
            port=config.app.port,
            debug=config.app.debug
        )
        
    except KeyboardInterrupt:
        print("\nAplicación interrumpida por el usuario")
    except Exception as e:
        logger = get_logger()
        logger.error(f"Error ejecutando aplicación: {str(e)}")
    finally:
        # Ejecutar shutdown
        loop.run_until_complete(shutdown())
        loop.close()
