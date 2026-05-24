import os
import io
import pytesseract
from PIL import Image
from typing import Dict, Any

class TesseractMissingError(Exception):
    """Custom exception raised when Tesseract OCR is required but not installed or not in the PATH."""
    pass

# Proactively configure Tesseract path on Windows systems if it's in the default installation directory
if os.name == 'nt':
    default_win_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    try:
        # Check if tesseract is already available in the system PATH
        pytesseract.get_tesseract_version()
    except Exception:
        # If not, check if it's in the standard Program Files directory
        if os.path.exists(default_win_path):
            pytesseract.pytesseract.tesseract_cmd = default_win_path

class OCRParser:
    """Helper class to check Tesseract status and perform OCR on images."""
    
    @staticmethod
    def is_available() -> bool:
        """Check if Tesseract OCR executable is available on this machine."""
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False

    @classmethod
    def ocr_image(cls, image: Image.Image, lang: str = "eng") -> str:
        """
        Runs OCR on a PIL image.
        
        Args:
            image (Image.Image): PIL Image object.
            lang (str): Language pack to use. Default is English ('eng').
            
        Returns:
            str: Extracted text.
            
        Raises:
            TesseractMissingError: If Tesseract executable is not found.
        """
        try:
            return pytesseract.image_to_string(image, lang=lang)
        except Exception as e:
            # Catch file-not-found/tesseract not installed exceptions
            err_str = str(e)
            if "tesseract is not installed" in err_str.lower() or isinstance(e, FileNotFoundError):
                raise TesseractMissingError(
                    "Tesseract OCR executable was not found on your system. "
                    "For OCR functionality on scanned documents and images, please install Tesseract: "
                    "https://github.com/UB-Mannheim/tesseract/wiki"
                )
            raise e

    @classmethod
    def parse_image_bytes(cls, image_bytes: bytes, file_name: str) -> Dict[str, Any]:
        """
        Parse raw image bytes by opening them with PIL and running OCR.
        
        Returns a standard parser output dictionary.
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))
        except Exception as e:
            raise ValueError(f"Could not open uploaded image: {str(e)}")

        # Run OCR
        text = cls.ocr_image(image)
        
        # Build metadata
        metadata = {
            "File Name": file_name,
            "Format": image.format or "Unknown",
            "Dimensions": f"{image.width}x{image.height} px",
            "Mode": image.mode,
            "OCR Engine": "Tesseract OCR"
        }
        
        return {
            "text": text,
            "metadata": metadata,
            "tables": [],
            "ocr_used": True
        }
