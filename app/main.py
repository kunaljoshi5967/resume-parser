"""
FastAPI application for resume parsing.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from pathlib import Path
from typing import Optional
import os

from app.models import UploadResponse, ResumeResponse, ErrorResponse, ExtractedData
from app.services.parser import ResumeParser
from app.utils.logger import log

# Initialize FastAPI app
app = FastAPI(
    title="Resume Parser API",
    description="Extract structured information from resumes using LLM",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize resume parser
parser = ResumeParser()

# Configuration
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc"}


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    log.info("Starting Resume Parser API")
    log.info(f"Max file size: {MAX_FILE_SIZE_MB}MB")
    log.info(f"Allowed extensions: {ALLOWED_EXTENSIONS}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    log.info("Shutting down Resume Parser API")


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - health check."""
    return {
        "status": "healthy",
        "service": "Resume Parser API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/api/upload",
            "retrieve": "/api/resume/{document_id}",
            "docs": "/docs"
        }
    }


@app.post(
    "/api/upload",
    response_model=UploadResponse,
    status_code=status.HTTP_200_OK,
    tags=["Resume"],
    responses={
        200: {"description": "Resume successfully processed"},
        400: {"model": ErrorResponse, "description": "Bad request - invalid file"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def upload_resume(file: UploadFile = File(..., description="Resume file (PDF or DOCX)")):
    """
    Upload and process a resume file.
    
    Accepts PDF or DOCX files and extracts structured information including:
    - Contact information
    - Professional summary
    - Work experience
    - Education
    - Skills
    - Certifications
    - Projects, awards, and more
    
    Returns a unique document ID for later retrieval.
    """
    log.info(f"Received upload request: {file.filename}")
    
    try:
        # Validate file presence
        if not file:
            log.warning("No file provided in request")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No file provided"
            )
        
        # Validate filename
        if not file.filename:
            log.warning("Empty filename")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid filename"
            )
        
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            log.warning(f"Invalid file extension: {file_ext}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file format. Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Validate file size
        if len(file_content) > MAX_FILE_SIZE_BYTES:
            log.warning(f"File too large: {len(file_content)} bytes")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE_MB}MB"
            )
        
        if len(file_content) == 0:
            log.warning("Empty file uploaded")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty"
            )
        
        # Save file
        file_path = parser.save_uploaded_file(file_content, file.filename)
        
        # Parse resume
        try:
            result = parser.parse_resume(file_path, file.filename)
        except ValueError as e:
            log.error(f"Parsing error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(e)
            )
        
        # Build response
        response = UploadResponse(
            document_id=result["document_id"],
            filename=result["filename"],
            status="success",
            extracted_data=result["extracted_data"],
            created_at=datetime.utcnow()
        )
        
        log.info(f"Successfully processed resume: {result['document_id']}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e).replace("{", "{{").replace("}", "}}")
        log.error(f"Unexpected error during upload: {error_msg}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.get(
    "/api/resume/{document_id}",
    response_model=ResumeResponse,
    status_code=status.HTTP_200_OK,
    tags=["Resume"],
    responses={
        200: {"description": "Resume data retrieved successfully"},
        404: {"model": ErrorResponse, "description": "Document not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_resume(document_id: str):
    """
    Retrieve previously extracted resume data by document ID.
    
    Returns the complete extracted information for a resume that was
    previously uploaded and processed.
    """
    log.info(f"Retrieving resume: {document_id}")
    
    try:
        # Retrieve from storage
        result = parser.get_resume(document_id)
        
        if result is None:
            log.warning(f"Document not found: {document_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document with ID '{document_id}' not found"
            )
        
        # Build response
        response = ResumeResponse(
            document_id=result["document_id"],
            filename=result["filename"],
            extracted_data=result["extracted_data"],
            created_at=datetime.utcnow()  # In production, store this in database
        )
        
        log.info(f"Successfully retrieved resume: {document_id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Unexpected error during retrieval: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    error_msg = str(exc).replace("{", "{{").replace("}", "}}")
    log.error(f"Unhandled exception: {error_msg}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "status_code": 500
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
