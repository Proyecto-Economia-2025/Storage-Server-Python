import sys
import os
from loguru import logger
from typing import Optional


class LoggingConfig:
    """Configuración centralizada de logging"""
    
    _instance: Optional['LoggingConfig'] = None
    _configured = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def setup_logging(self, logging_config):
        """Configura el sistema de logging usando Loguru"""
        
        if self._configured:
            return logger
            
        # Remover el handler por defecto de loguru
        logger.remove()
        
        # Crear directorio de logs si no existe
        if logging_config.log_file_path:
            log_dir = os.path.dirname(logging_config.log_file_path)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir, exist_ok=True)
        
        # Configurar handler para consola
        logger.add(
            sys.stderr,
            format=logging_config.log_format,
            level=logging_config.log_level,
            colorize=True,
            enqueue=True
        )
        
        # Configurar handler para archivo (si está configurado)
        if logging_config.log_file_path:
            logger.add(
                logging_config.log_file_path,
                format=logging_config.log_format,
                level=logging_config.log_level,
                rotation=logging_config.max_log_file_size,
                retention=f"{logging_config.log_retention} days",
                compression="zip",
                enqueue=True,
                serialize=False
            )
        
        self._configured = True
        return logger
    
    def get_logger(self):
        """Obtiene la instancia configurada del logger"""
        return logger
    
    def is_configured(self) -> bool:
        """Verifica si el logging ya está configurado"""
        return self._configured


# Instancia global
logging_config = LoggingConfig()