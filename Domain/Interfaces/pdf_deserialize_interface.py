from abc import ABC, abstractmethod
from typing import Any

@abstractmethod
class IPDFdeserialize(ABC):
    def deserialize_pdf(self, filePath)-> None:
        pass
