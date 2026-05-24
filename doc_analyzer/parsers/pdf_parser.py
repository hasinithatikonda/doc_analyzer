import fitz  # PyMuPDF
import io
from PIL import Image
from typing import Dict, Any, List
from parsers.base_parser import BaseParser
from parsers.ocr_parser import OCRParser, TesseractMissingError

class PDFParser(BaseParser):
    """
    Parser for PDF files. Uses PyMuPDF (fitz) for text extraction,
    and falls back to Tesseract OCR for scanned/image-only pages if available.
    """
    
    def parse(self, file_content: bytes, file_name: str) -> Dict[str, Any]:
        try:
            # Open PDF from bytes stream
            doc = fitz.open(stream=file_content, filetype="pdf")
        except Exception as e:
            raise ValueError(f"Could not read PDF file: {str(e)}")
            
        full_text = []
        metadata = {
            "File Name": file_name,
            "Page Count": len(doc),
            "Title": doc.metadata.get("title", "") or "Unknown",
            "Author": doc.metadata.get("author", "") or "Unknown",
            "Subject": doc.metadata.get("subject", "") or "Unknown",
            "Creator": doc.metadata.get("creator", "") or "Unknown",
            "Producer": doc.metadata.get("producer", "") or "Unknown",
        }
        
        tables: List[Any] = []
        ocr_used = False
        ocr_failed_pages = []
        
        # Read page by page
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            # Simple heuristic: if page text is extremely short, it is likely a scanned document/page
            if len(text.strip()) < 50:
                # Try OCR
                if OCRParser.is_available():
                    try:
                        # Render page to image bytes at 150 DPI (good balance of OCR accuracy and speed)
                        pix = page.get_pixmap(dpi=150)
                        img_data = pix.tobytes("png")
                        img = Image.open(io.BytesIO(img_data))
                        
                        ocr_text = OCRParser.ocr_image(img)
                        full_text.append(f"--- [Page {page_num + 1} (Scanned - OCR Parsed)] ---\n{ocr_text}")
                        ocr_used = True
                    except Exception as e:
                        # OCR failed or errored out
                        ocr_failed_pages.append(page_num + 1)
                        full_text.append(f"--- [Page {page_num + 1} (Scanned - Text Extraction Failed)] ---\n[OCR failed to parse this page]")
                else:
                    # OCR not available
                    ocr_failed_pages.append(page_num + 1)
                    full_text.append(
                        f"--- [Page {page_num + 1} (Scanned - OCR Unavailable)] ---\n"
                        f"[This page appears to be scanned. OCR is not available to extract text. "
                        f"Tesseract OCR must be installed on the system to extract scanned pages.]"
                    )
            else:
                # Digital text available
                full_text.append(f"--- [Page {page_num + 1}] ---\n{text}")
                
            # Attempt to extract tables if page has digital structures (using PyMuPDF's built-in table finder)
            try:
                # PyMuPDF has a find_tables method in newer versions (1.23.0+)
                page_tables = page.find_tables()
                if page_tables:
                    for i, table in enumerate(page_tables):
                        extracted_table = table.extract()
                        if extracted_table:
                            tables.append({
                                "page": page_num + 1,
                                "table_index": i + 1,
                                "data": extracted_table
                            })
            except Exception:
                # Fallback silently if table extraction is not supported in this PyMuPDF version
                pass
                
        # Close PDF document
        doc.close()
        
        # Add OCR notice to metadata if applicable
        if ocr_used:
            metadata["OCR Applied"] = "Yes (Some or all pages were scanned)"
        if ocr_failed_pages:
            metadata["OCR Missing/Failed Pages"] = ", ".join(map(str, ocr_failed_pages))
            
        return {
            "text": "\n\n".join(full_text),
            "metadata": metadata,
            "tables": tables,
            "ocr_used": ocr_used
        }
