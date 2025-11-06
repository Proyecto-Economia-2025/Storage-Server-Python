from Domain.Interfaces.save_pdf_service_interface import ISavePDFService
from Domain.Interfaces.pdf_saver_interface import IPdfSaver
from Domain.Interfaces.pdf_deserialize_interface import IPDFdeserialize
from Domain.Models.BaseRequest import BaseRequest
from logging_config import get_logger
from typing import Optional
import traceback

class SavePDFService(ISavePDFService):

    def __init__(self, pdf_saver: IPdfSaver, pdf_deserialize: IPDFdeserialize):
        self._pdf_saver = pdf_saver
        self._pdf_deserialize = pdf_deserialize
        self.logger = get_logger()

    def save_pdf_service(self, file_object, upload_directory, base_request: Optional[BaseRequest] = None):
        correlation_id = base_request.correlation_id if base_request else "unknown"
        
        self.logger.info(f"[{correlation_id}] Iniciando procesamiento de PDF")
        
        try:
            # Paso 1: Guardar archivo
            self.logger.info(f"[{correlation_id}] Guardando archivo PDF en {upload_directory}")
            save_result = self._pdf_saver.save_pdf(file_object, upload_directory, base_request.correlation_id)
            
            if not save_result["success"]:
                error_msg = f"Error guardando PDF: {save_result.get('error', 'Error desconocido')}"
                self.logger.error(f"[{correlation_id}] {error_msg}")
                return save_result
            
            filePath = save_result["path"]
            file_size = save_result.get("file_size", "unknown")
            self.logger.info(f"[{correlation_id}] Archivo guardado exitosamente en: {filePath} ({file_size} bytes)")
            
            # Paso 2: Deserializar PDF
            self.logger.info(f"[{correlation_id}] Iniciando deserialización del PDF")
            deserialized_data = self._pdf_deserialize.deserialize_pdf(filePath)
            
            if not deserialized_data["success"]:
                error_msg = f"Error deserializando PDF: {deserialized_data.get('error', 'Error desconocido')}"
                self.logger.error(f"[{correlation_id}] {error_msg}")
                return deserialized_data
            
            # Log información de la deserialización
            pages_count = deserialized_data.get("pages_count", "unknown")
            text_length = len(str(deserialized_data.get("text", "")))
            self.logger.info(f"[{correlation_id}] Deserialización completada. Páginas: {pages_count}, Texto extraído: {text_length} caracteres")
            
            self.logger.info(f"[{correlation_id}] PDF procesado exitosamente")
            
            return {
                "status": "success",
                "message": "Documento procesado exitosamente.",
                "data_extracted": deserialized_data
            }
            
        except Exception as e:
            error_msg = f"Error no controlado procesando PDF: {str(e)}"
            stack_trace = traceback.format_exc()
            
            self.logger.error(f"[{correlation_id}] {error_msg}")
            self.logger.error(f"[{correlation_id}] Stack trace:\n{stack_trace}")
            
            return {
                "status": "error",
                "error": error_msg
            }