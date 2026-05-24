from typing import Dict, Any
from parsers.base_parser import BaseParser

class TxtParser(BaseParser):
    """
    Parser for plain text (.txt) files.
    Tries multiple encodings to ensure robust decoding.
    """
    
    def parse(self, file_content: bytes, file_name: str) -> Dict[str, Any]:
        encodings = ["utf-8", "cp1252", "latin-1", "utf-16"]
        decoded_text = None
        matched_encoding = None
        
        for enc in encodings:
            try:
                decoded_text = file_content.decode(enc)
                matched_encoding = enc
                break
            except UnicodeDecodeError:
                continue
                
        if decoded_text is None:
            raise ValueError(
                "Could not decode text file. The file encoding is not supported. "
                "Please save the file as UTF-8 encoded text and try again."
            )
            
        metadata = {
            "File Name": file_name,
            "Character Count": len(decoded_text),
            "Line Count": len(decoded_text.splitlines()),
            "Word Count": len(decoded_text.split()),
            "Encoding": matched_encoding,
        }
        
        return {
            "text": decoded_text,
            "metadata": metadata,
            "tables": [],
            "ocr_used": False
        }
