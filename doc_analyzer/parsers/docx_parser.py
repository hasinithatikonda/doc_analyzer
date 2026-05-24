import io
import docx
from typing import Dict, Any, List
from parsers.base_parser import BaseParser

class DocxParser(BaseParser):
    """
    Parser for Microsoft Word (.docx) files.
    Extracts text paragraphs and structural tables.
    """
    
    def parse(self, file_content: bytes, file_name: str) -> Dict[str, Any]:
        try:
            doc = docx.Document(io.BytesIO(file_content))
        except Exception as e:
            raise ValueError(f"Could not read Word document: {str(e)}")
            
        full_text = []
        
        # Extract paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text)
                
        # Extract tables
        tables = []
        for table_idx, table in enumerate(doc.tables):
            table_data = []
            for row in table.rows:
                # Extract text from cells
                row_cells = [cell.text.strip() for cell in row.cells]
                # Merge logic: python-docx repeats merged cell values. We keep it simple.
                table_data.append(row_cells)
                
            if table_data:
                tables.append({
                    "table_index": table_idx + 1,
                    "data": table_data
                })
                
                # Append readable text representation of the table for context
                table_lines = []
                for row in table_data:
                    table_lines.append(" | ".join(row))
                full_text.append(f"\n--- [Table {table_idx + 1}] ---\n" + "\n".join(table_lines) + "\n")
                
        metadata = {
            "File Name": file_name,
            "Paragraph Count": len(doc.paragraphs),
            "Table Count": len(doc.tables),
            "Author": doc.core_properties.author or "Unknown",
            "Created": str(doc.core_properties.created) if doc.core_properties.created else "Unknown",
            "Last Modified By": doc.core_properties.last_modified_by or "Unknown",
            "Modified": str(doc.core_properties.modified) if doc.core_properties.modified else "Unknown",
        }
        
        return {
            "text": "\n\n".join(full_text),
            "metadata": metadata,
            "tables": tables,
            "ocr_used": False
        }
