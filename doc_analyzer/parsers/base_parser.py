from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseParser(ABC):
    @abstractmethod
    def parse(self, file_content: bytes, file_name: str) -> Dict[str, Any]:
        """
        Parses the file content and extracts text, metadata, and structural tables.
        
        Args:
            file_content (bytes): The raw file bytes.
            file_name (str): The name of the file (used for metadata and extension tracking).
            
        Returns:
            Dict[str, Any]: A dictionary containing:
                - 'text' (str): The raw extracted text from the document.
                - 'metadata' (Dict[str, Any]): Metadata about the file (size, page count, author, etc.).
                - 'tables' (List[Any]): A list of extracted tables (as lists of lists or dicts), if any.
                - 'ocr_used' (bool): True if OCR was required and used, False otherwise.
        """
        pass
