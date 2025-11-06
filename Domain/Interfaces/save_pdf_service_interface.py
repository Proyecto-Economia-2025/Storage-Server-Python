from abc import ABC, abstractmethod
from typing import Any

class ISavePDFService(ABC):

    @abstractmethod
    def save_pdf_service(self, file_object, upload_directory)->None:
        pass