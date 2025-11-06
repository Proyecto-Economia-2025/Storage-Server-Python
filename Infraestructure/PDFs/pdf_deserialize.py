from pypdf import PdfReader
from Domain.Interfaces.pdf_deserialize_interface import IPDFdeserialize

class PDFdeserialize (IPDFdeserialize):
    #Metodo para deserialzar un pdf
    def deserialize_pdf(self, filePath):
        try:
            reader = PdfReader(filePath)

            numPages = len(reader.pages)

            firstPage = ""

            if numPages > 0:
                firstPage = reader.pages[0].extract_text()

            return {
                "success": True,
                "pages": numPages,
                "title": reader.metadata.title,
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Fallo al deserializar{str(e)}"
            }