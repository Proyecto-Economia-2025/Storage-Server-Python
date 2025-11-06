import sys
import os
from loguru import logger
from config import config


def setup_logging():
    """Configura el sistema de logging usando Loguru"""
    
    # Remover el handler por defecto de loguru
    logger.remove()
    
    # Crear directorio de logs si no existe
    if config.logging.log_file_path:
        log_dir = os.path.dirname(config.logging.log_file_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
    
    # Configurar handler para consola
    logger.add(
        sys.stderr,
        format=config.logging.log_format,
        level=config.logging.log_level,
        colorize=True,
        enqueue=True
    )
    
    # Configurar handler para archivo (si está configurado)
    if config.logging.log_file_path:
        logger.add(
            config.logging.log_file_path,
            format=config.logging.log_format,
            level=config.logging.log_level,
            rotation=config.logging.max_log_file_size,
            retention=f"{config.logging.log_retention} days",
            compression="zip",
            enqueue=True,
            serialize=False
        )
    
    # Log de inicio
    logger.info(f"Logging configurado para {config.app.service_name} v{config.app.version}")
    logger.info(f"Nivel de log: {config.logging.log_level}")
    if config.logging.log_file_path:
        logger.info(f"Archivo de log: {config.logging.log_file_path}")
    
    return logger


def get_logger():
    """Obtiene la instancia configurada del logger"""
    return logger


# Configurar logging al importar el módulo
setup_logging()
