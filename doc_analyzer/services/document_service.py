import os
from typing import Dict, Any
from parsers.pdf_parser import PDFParser
from parsers.docx_parser import DocxParser
from parsers.txt_parser import TxtParser
from parsers.ocr_parser import OCRParser

class DocumentService:
    """
    Service class that acts as the entrypoint for parsing any supported document.
    Routes documents based on extension to their corresponding parser.
    """
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """Converts raw bytes count into a human-readable string."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} GB"

    @classmethod
    def parse_document(cls, file_content: bytes, file_name: str) -> Dict[str, Any]:
        """
        Parses document bytes according to file type.
        
        Args:
            file_content (bytes): Uploaded file content bytes.
            file_name (str): Original file name.
            
        Returns:
            Dict[str, Any]: Parser results with text, metadata, tables, and OCR status.
        """
        _, ext = os.path.splitext(file_name.lower())
        
        if ext == '.pdf':
            parser = PDFParser()
            result = parser.parse(file_content, file_name)
        elif ext == '.docx':
            parser = DocxParser()
            result = parser.parse(file_content, file_name)
        elif ext == '.txt':
            parser = TxtParser()
            result = parser.parse(file_content, file_name)
        elif ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp', '.webp']:
            result = OCRParser.parse_image_bytes(file_content, file_name)
        else:
            raise ValueError(
                f"Unsupported file extension: '{ext}'. "
                "Supported formats are: PDF, Word (DOCX), Text (TXT), and Images (PNG, JPG, JPEG, TIFF, BMP, WebP)."
            )
            
        # Enrich result with shared metadata calculations
        raw_text = result.get("text", "")
        metadata = result.get("metadata", {})
        
        if "File Size" not in metadata:
            metadata["File Size"] = cls.format_file_size(len(file_content))
        if "File Extension" not in metadata:
            metadata["File Extension"] = ext.upper()[1:]
        if "Word Count" not in metadata:
            metadata["Word Count"] = len(raw_text.split())
        if "Character Count" not in metadata:
            metadata["Character Count"] = len(raw_text)
            
        result["metadata"] = metadata
        return result
