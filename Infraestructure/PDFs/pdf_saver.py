import os 
from werkzeug.utils import secure_filename # pyright: ignore[reportMissingImports]
from Domain.Interfaces.pdf_saver_interface import IPdfSaver

class PDFSaver (IPdfSaver):
    #Metodo para guardar un pdf
    def save_pdf(self, fileObject, uploadDirectory, correlationID):
        if not os.path.exists(uploadDirectory):
            try:
                os.makedirs(uploadDirectory)
            except Exception as e:
                return {"success": False, "error": f"Fallo al crear carpeta: {str(e)}"}
            
        
        originalFileName = secure_filename(fileObject.filename)

        nameOnly = os.path.splitext(originalFileName)[0]

        finalName = f"{nameOnly}-{correlationID}.pdf"

        filePath = os.path.join(uploadDirectory, finalName)

        try:
            fileObject.save(filePath)
        except Exception as e:
            return {"success": False, "error": f"Fallo al guardar el archivo: {str(e)}"}

        return {"success": True, "path": filePath}