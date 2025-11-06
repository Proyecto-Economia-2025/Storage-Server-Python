import os
import uuid
import time
import traceback
import socket
from datetime import datetime
from flask import Flask, jsonify, request, g, send_file
from Application.Services.save_pdf_service import SavePDFService
from Infraestructure.PDFs.pdf_saver import PDFSaver
from Infraestructure.PDFs.pdf_deserialize import PDFdeserialize
from Domain.Models.BaseRequest import BaseRequest
from logging_config import get_logger
from config import config

app = Flask(__name__)
logger = get_logger()

# Configuración
UPLOAD_DIR = config.app.upload_dir
pdf_saver_i = PDFSaver()
pdf_deserialize_i = PDFdeserialize()
pdf_service = SavePDFService(pdf_saver=pdf_saver_i, pdf_deserialize=pdf_deserialize_i)


@app.before_request
def correlation_id_middleware():
    """
    Middleware para manejar Correlation ID similar a CorrelationIdMiddleware en C#.
    Se ejecuta antes de cada request.
    """
    # Obtener o generar correlation ID
    correlation_id = request.headers.get('X-Correlation-ID')
    is_new_correlation_id = correlation_id is None
    
    if is_new_correlation_id:
        correlation_id = str(uuid.uuid4())
    
    # Guardar en el contexto de Flask
    g.correlation_id = correlation_id
    g.is_new_correlation_id = is_new_correlation_id
    g.request_start_time = time.time()
    
    # Agregar metadata del servicio Storage
    g.service_name = "Storage Server"
    g.server_host = socket.gethostname()
    g.timestamp = datetime.utcnow().isoformat() + 'Z'
    
    # Log inicio del request
    logger.info(
        f"Iniciando request {correlation_id} - Servicio: Storage Server, "
        f"Método: {request.method}, Ruta: {request.path}, "
        f"Origen: {'Generado' if is_new_correlation_id else 'Recibido'}, "
        f"Timestamp: {g.timestamp}"
    )


@app.after_request
def add_correlation_headers(response):
    """
    Middleware para agregar headers de correlación a la respuesta.
    Se ejecuta después de cada request.
    """
    if hasattr(g, 'correlation_id'):
        response.headers['X-Correlation-ID'] = g.correlation_id
        response.headers['X-Service'] = "Storage Server"
        response.headers['X-Server-Host'] = g.server_host
        
        # Calcular tiempo de ejecución
        execution_time = int((time.time() - g.request_start_time) * 1000)
        success = 200 <= response.status_code < 300
        
        # Log finalización del request
        logger.info(
            f"Request completado {g.correlation_id} - Servicio: Storage Server, "
            f"Status: {response.status_code}, Duración: {execution_time}ms, "
            f"Servidor: {g.server_host}, Success: {success}"
        )
    
    return response


def create_base_request(endpoint: str) -> BaseRequest:
    """Crea un objeto BaseRequest para tracking usando datos del middleware"""
    return BaseRequest(
        correlation_id=g.correlation_id,
        service="Storage Server",
        endpoint=endpoint,
        timestamp=datetime.utcnow(),
        server_host=g.server_host
    )


@app.route('/receive-pdf', methods=['POST'])
def getPDF():
    start_time = time.time()
    base_request = create_base_request('/receive-pdf')
    
    # Log inicio de request (solo logging estándar)
    logger.info(f"[{base_request.correlation_id}] Iniciando {base_request.endpoint}")
    logger.info(f"[{base_request.correlation_id}] Archivos recibidos: {len(request.files)}, PDF presente: {'pdf' in request.files}")
    
    try:
        # Validar que se envío un archivo PDF
        if 'pdf' not in request.files:
            error_msg = "No se encontró archivo PDF en la request"
            logger.error(f"[{base_request.correlation_id}] {error_msg}")
            
            execution_time = int((time.time() - start_time) * 1000)
            logger.info(f"[{base_request.correlation_id}] Completado {base_request.endpoint} con error en {execution_time}ms")
            
            return jsonify({
                "error": error_msg,
                "correlation_id": base_request.correlation_id
            }), 400
        
        fileObject = request.files['pdf']
        
        # Log información del archivo
        file_size = len(fileObject.read())
        fileObject.seek(0)  # Reset file pointer
        
        logger.info(f"[{base_request.correlation_id}] Procesando archivo: {fileObject.filename}, "
                   f"tipo: {fileObject.content_type}, tamaño: {file_size} bytes")
        
        # Procesar archivo con el servicio (aquí se harán los logs de Kafka)
        result = pdf_service.save_pdf_service(fileObject, UPLOAD_DIR, base_request)
        
        execution_time = int((time.time() - start_time) * 1000)
        
        if result["status"] == "success":
            # Log éxito
            logger.info(f"[{base_request.correlation_id}] Completado {base_request.endpoint} "
                       f"exitosamente en {execution_time}ms")
            
            # Agregar correlation_id a la respuesta
            result["correlation_id"] = base_request.correlation_id
            return jsonify(result), 201
        
        else:
            # Log error
            error_msg = result.get("error", "Error desconocido procesando PDF")
            logger.error(f"[{base_request.correlation_id}] Error en {base_request.endpoint}: {error_msg}")
            logger.info(f"[{base_request.correlation_id}] Completado {base_request.endpoint} con error en {execution_time}ms")
            
            return jsonify({
                "error": "Fallo al procesar pdf",
                "detalles": error_msg,
                "correlation_id": base_request.correlation_id
            }), 422
            
    except Exception as e:
        execution_time = int((time.time() - start_time) * 1000)
        error_msg = f"Error no controlado: {str(e)}"
        stack_trace = traceback.format_exc()
        
        # Log error crítico
        logger.error(f"[{base_request.correlation_id}] {error_msg}")
        logger.error(f"[{base_request.correlation_id}] Stack trace: {stack_trace}")
        logger.info(f"[{base_request.correlation_id}] Completado {base_request.endpoint} con error en {execution_time}ms")
        
        return jsonify({
            "error": "Error interno del servidor",
            "correlation_id": base_request.correlation_id
        }), 500
    

#Endpoint para obtener el pdf (funciona para message server y email server)
@app.route('/pdf-storage/<correlation_id>', methods=['GET'])
def get_pdf_by_correlation_id(correlation_id):
    start_time = time.time()
    base_request = create_base_request(f'/pdf-storage/{correlation_id}')
    
    logger.info(f"[{base_request.correlation_id}] Solicitando PDF con ID: {correlation_id}")
    
    try:
        if not os.path.isdir(UPLOAD_DIR):
             logger.error(f"[{base_request.correlation_id}] DIRECTORIO NO ENCONTRADO O NO ACCESIBLE: {UPLOAD_DIR}")
             return jsonify({"error": "Configuración de almacenamiento incorrecta"}), 500

        target_suffix = f"-{correlation_id}.pdf"
        found_file = None

        for filename in os.listdir(UPLOAD_DIR):
            if filename.endswith(target_suffix):
                found_file = filename
                break 

        if not found_file:
            logger.warning(f"[{base_request.correlation_id}] PDF no encontrado para ID: {correlation_id}")
            return jsonify({"error": "Recurso no encontrado"}), 404
        
        file_path_relative = os.path.join(UPLOAD_DIR, found_file)

        file_path_absolute = os.path.abspath(file_path_relative)

        logger.info(f"[{base_request.correlation_id}] Intentando enviar ruta ABSOLUTA: {file_path_absolute}")

        return send_file(
            file_path_absolute,
            mimetype='application/pdf',
            as_attachment=False,
            download_name=found_file
        )

    except Exception as e:
        logger.error(f"[{base_request.correlation_id}] Error no controlado en la obtención: {str(e)}")
        return jsonify({
            "error": "Error interno del servidor",
            "correlation_id": base_request.correlation_id
        }), 500