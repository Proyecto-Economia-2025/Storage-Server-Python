from abc import ABC, abstractmethod
from typing import Any, Dict

class IPdfSaver(ABC):

    @abstractmethod
    def save_pdf(self, fileObject, uploadDirectory) -> None:
        pass


