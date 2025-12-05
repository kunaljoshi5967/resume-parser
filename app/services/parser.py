"""
Resume parser service for extracting text and processing resumes.
"""
import os
import uuid
from pathlib import Path
from typing import Dict, Any, Optional
import fitz  # PyMuPDF
from docx import Document
from app.utils.logger import log
from app.services.llm_service import LLMService
from app.models import ExtractedData


class ResumeParser:
    """Service for parsing resumes and extracting information."""
    
    def __init__(self):
        """Initialize resume parser with LLM service."""
        self.llm_service = LLMService()
        self.upload_dir = Path("data/uploads")
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        
        # In-memory storage for demo (use database in production)
        self.storage: Dict[str, Dict[str, Any]] = {}
        
    def parse_resume(self, file_path: str, filename: str) -> Dict[str, Any]:
        """
        Parse resume file and extract structured information.
        
        Args:
            file_path: Path to the uploaded file
            filename: Original filename
            
        Returns:
            Dictionary with document_id and extracted data
        """
        log.info(f"Parsing resume: {filename}")
        
        # Extract text from file
        text = self._extract_text(file_path, filename)
        
        if not text or len(text.strip()) < 50:
            raise ValueError("Could not extract sufficient text from the resume. File may be corrupted or empty.")
        
        log.debug(f"Extracted {len(text)} characters from resume")
        
        # Use LLM to extract structured data
        extracted_dict = self.llm_service.extract_resume_data(text)
        
        # Validate with Pydantic model
        extracted_data = ExtractedData(**extracted_dict)
        
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        
        # Store in memory (use database in production)
        self.storage[document_id] = {
            "document_id": document_id,
            "filename": filename,
            "extracted_data": extracted_data.model_dump(),
            "file_path": file_path
        }
        
        log.info(f"Successfully parsed resume with document_id: {document_id}")
        
        return {
            "document_id": document_id,
            "filename": filename,
            "extracted_data": extracted_data
        }
    
    def get_resume(self, document_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve stored resume data by document ID.
        
        Args:
            document_id: Unique document identifier
            
        Returns:
            Dictionary with resume data or None if not found
        """
        log.info(f"Retrieving resume with document_id: {document_id}")
        
        if document_id not in self.storage:
            log.warning(f"Document not found: {document_id}")
            return None
        
        data = self.storage[document_id].copy()
        # Convert extracted_data back to ExtractedData model
        data["extracted_data"] = ExtractedData(**data["extracted_data"])
        
        return data
    
    def _extract_text(self, file_path: str, filename: str) -> str:
        """
        Extract text from PDF or DOCX file.
        
        Args:
            file_path: Path to the file
            filename: Original filename
            
        Returns:
            Extracted text
        """
        file_ext = Path(filename).suffix.lower()
        
        try:
            if file_ext == ".pdf":
                return self._extract_from_pdf(file_path)
            elif file_ext in [".docx", ".doc"]:
                return self._extract_from_docx(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
        except Exception as e:
            log.error(f"Error extracting text from {filename}: {str(e)}")
            raise
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file using PyMuPDF.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        text = ""
        try:
            with fitz.open(file_path) as doc:
                for page_num, page in enumerate(doc, 1):
                    page_text = page.get_text()
                    text += page_text
                    log.debug(f"Extracted {len(page_text)} chars from page {page_num}")
        except Exception as e:
            log.error(f"Error reading PDF: {str(e)}")
            raise ValueError(f"Failed to read PDF file: {str(e)}")
        
        return text.strip()
    
    def _extract_from_docx(self, file_path: str) -> str:
        """
        Extract text from DOCX file.
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            Extracted text
        """
        text = ""
        try:
            doc = Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
        except Exception as e:
            log.error(f"Error reading DOCX: {str(e)}")
            raise ValueError(f"Failed to read DOCX file: {str(e)}")
        
        return text.strip()
    
    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        Save uploaded file to disk.
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            
        Returns:
            Path to saved file
        """
        # Generate unique filename to avoid collisions
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = self.upload_dir / unique_filename
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        log.info(f"Saved file: {unique_filename}")
        return str(file_path)
