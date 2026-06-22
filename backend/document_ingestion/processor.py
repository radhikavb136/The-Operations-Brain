import os
import shutil
from typing import List, Dict, Any
import PyPDF2
import pdfplumber
from docx import Document
import openpyxl
from PIL import Image
import pytesseract
import json
from datetime import datetime
import re

class DocumentProcessor:
    def __init__(self, upload_dir: str = "./data/uploads"):
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
        
    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """Save uploaded file to disk"""
        file_path = os.path.join(self.upload_dir, filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        return file_path
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF using pdfplumber"""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
        return text
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from Word document"""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            print(f"Error extracting text from DOCX: {e}")
        return text
    
    def extract_text_from_excel(self, file_path: str) -> str:
        """Extract text from Excel file"""
        text = ""
        try:
            wb = openpyxl.load_workbook(file_path)
            for sheet in wb:
                for row in sheet.iter_rows(values_only=True):
                    text += " ".join([str(cell) if cell is not None else "" for cell in row]) + "\n"
        except Exception as e:
            print(f"Error extracting text from Excel: {e}")
        return text
    
    def extract_text_from_image(self, file_path: str) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            return ""
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract structured entities from text using regex patterns"""
        entities = {
            "equipment_tags": [],
            "dates": [],
            "personnel": [],
            "failure_modes": [],
            "regulatory_refs": []
        }
        
        # Equipment tags (e.g., P-104, M-201, V-301)
        equipment_pattern = r'\b[A-Z]{1,2}-\d{3,4}\b'
        entities["equipment_tags"] = list(set(re.findall(equipment_pattern, text)))
        
        # Dates (multiple formats)
        date_pattern = r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}-\d{2}-\d{2}'
        entities["dates"] = list(set(re.findall(date_pattern, text)))
        
        # Personnel names (simplified pattern)
        personnel_pattern = r'\b[A-Z][a-z]+ [A-Z][a-z]+\b'
        entities["personnel"] = list(set(re.findall(personnel_pattern, text)))
        
        # Common failure modes
        failure_keywords = ["leak", "overheat", "vibration", "corrosion", "cavitation", 
                           "seal failure", "bearing failure", "motor failure", "blockage"]
        entities["failure_modes"] = [kw for kw in failure_keywords if kw.lower() in text.lower()]
        
        # Regulatory references
        regulatory_pattern = r'\b(?:ISO|API|ASME|ASTM|IEC|NFPA)-\d+\b'
        entities["regulatory_refs"] = list(set(re.findall(regulatory_pattern, text)))
        
        return entities
    
    def process_document(self, file_path: str, filename: str) -> Dict[str, Any]:
        """Process document and extract text and entities"""
        file_ext = filename.split('.')[-1].lower()
        
        text = ""
        if file_ext == 'pdf':
            text = self.extract_text_from_pdf(file_path)
        elif file_ext in ['docx', 'doc']:
            text = self.extract_text_from_docx(file_path)
        elif file_ext in ['xlsx', 'xls']:
            text = self.extract_text_from_excel(file_path)
        elif file_ext in ['png', 'jpg', 'jpeg', 'tiff', 'bmp']:
            text = self.extract_text_from_image(file_path)
        else:
            text = "Unsupported file format"
        
        entities = self.extract_entities(text)
        
        return {
            "filename": filename,
            "file_path": file_path,
            "file_type": file_ext,
            "text": text,
            "entities": entities,
            "processed_at": datetime.now().isoformat(),
            "text_length": len(text)
        }
