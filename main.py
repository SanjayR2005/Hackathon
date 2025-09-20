"""
FastAPI OMR Evaluation System
Main application with all API endpoints
"""
import os
import logging
import uuid
import re
import magic
from datetime import datetime
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Response, Depends, Security
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security.api_key import APIKeyHeader
import aiofiles

from models import (
    UploadSheetRequest, UploadSheetResponse, AnswerKeyUpload, AnswerKeyResponse,
    StudentResult, StatsResponse, SubjectScore, ErrorResponse, ResultsFilter
)
from database import DatabaseManager
from omr_processing import OMRProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Lifespan event (modern FastAPI approach)
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("OMR Evaluation System starting up...")
    logger.info("Database initialized")
    logger.info("OMR processor ready")
    yield
    # Shutdown
    logger.info("OMR Evaluation System shutting down...")

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="OMR Evaluation System",
    description="FastAPI-based OMR sheet processing and evaluation system",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware with restricted settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5000"],  # Restrict to specific origins
    allow_credentials=False,  # Disable credentials with wildcard
    allow_methods=["GET", "POST"],  # Only allow needed methods
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],
)

# Initialize components
db_manager = DatabaseManager()
omr_processor = OMRProcessor()

# Security configuration
API_KEY = os.getenv("OMR_API_KEY")
if not API_KEY or API_KEY == "your-secure-api-key-here":
    logger.error("OMR_API_KEY environment variable must be set to a secure value")
    raise ValueError("Secure API key required for production")
API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)

# File upload limits
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB limit
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/tiff", "image/bmp"}

# Ensure directories exist
UPLOAD_DIR = Path("uploads")
PROCESSED_DIR = Path("processed")
UPLOAD_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)

# Utility functions
def sanitize_student_id(student_id: str) -> str:
    """Sanitize student ID to prevent path traversal attacks"""
    if not student_id:
        raise HTTPException(status_code=400, detail="Student ID cannot be empty")
    
    # Only allow alphanumeric characters, hyphens, and underscores
    sanitized = re.sub(r'[^A-Za-z0-9_-]', '', student_id)
    
    if not sanitized:
        raise HTTPException(status_code=400, detail="Student ID contains invalid characters")
    
    if len(sanitized) > 50:  # Reasonable length limit
        raise HTTPException(status_code=400, detail="Student ID too long")
    
    return sanitized

async def validate_image_file(file: UploadFile) -> None:
    """Validate uploaded image file with magic bytes and size checks"""
    # Read a chunk to check file type with magic bytes
    initial_chunk = await file.read(2048)  # Read 2KB for magic bytes detection
    await file.seek(0)  # Reset file pointer
    
    # Validate using magic bytes
    try:
        file_type = magic.from_buffer(initial_chunk, mime=True)
        if file_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=400, detail=f"Invalid file type detected: {file_type}. Only JPEG, PNG, TIFF, and BMP images are allowed")
    except Exception as e:
        raise HTTPException(status_code=400, detail="Unable to determine file type")
    
    # Validate content type header as secondary check
    if not file.content_type or file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Invalid content type. Only JPEG, PNG, TIFF, and BMP images are allowed")

async def verify_api_key(api_key: str = Security(API_KEY_HEADER)):
    """Verify API key for protected endpoints"""
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "OMR Evaluation System API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "upload_sheet": "POST /upload-sheet",
            "upload_answer_key": "POST /upload-answer-key", 
            "get_student_result": "GET /results/{student_id}",
            "get_all_results": "GET /results",
            "get_statistics": "GET /stats",
            "export_csv": "GET /export-csv"
        }
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# POST /upload-sheet endpoint
@app.post("/upload-sheet", response_model=UploadSheetResponse)
async def upload_sheet(
    file: UploadFile = File(...),
    student_id: str = Form(...),
    exam_version: int = Form(...)
):
    """
    Upload and process OMR sheet
    Accept scanned OMR image + exam version + student ID. Runs evaluation pipeline, stores results.
    """
    try:
        # Validate exam version
        if exam_version < 1 or exam_version > 4:
            raise HTTPException(status_code=400, detail="Exam version must be between 1 and 4")
        
        # Sanitize student ID to prevent path traversal
        sanitized_student_id = sanitize_student_id(student_id)
        
        # Validate uploaded file
        await validate_image_file(file)
        
        # Generate unique filename with sanitized student ID
        if not file.filename:
            raise HTTPException(status_code=400, detail="Filename is required")
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{sanitized_student_id}_{exam_version}_{uuid.uuid4().hex}{file_extension}"
        upload_path = UPLOAD_DIR / unique_filename
        
        # Save uploaded file with size limit enforcement
        total_size = 0
        async with aiofiles.open(upload_path, 'wb') as f:
            while chunk := await file.read(8192):  # Read in 8KB chunks
                total_size += len(chunk)
                if total_size > MAX_FILE_SIZE:
                    # Remove partial file and raise error
                    try:
                        os.remove(upload_path)
                    except:
                        pass
                    raise HTTPException(status_code=400, detail=f"File too large. Maximum size: {MAX_FILE_SIZE//1024//1024}MB")
                await f.write(chunk)
        
        logger.info(f"Uploaded file saved: {upload_path}")
        
        # Get answer key for this exam version
        answer_key = db_manager.get_answer_key(exam_version)
        if not answer_key:
            raise HTTPException(
                status_code=400, 
                detail=f"No answer key found for exam version {exam_version}"
            )
        
        # Process OMR sheet
        processed_filename = f"processed_{unique_filename}"
        processed_path = PROCESSED_DIR / processed_filename
        
        detected_answers, confidence_scores, success = omr_processor.process_omr_sheet(
            str(upload_path), str(processed_path)
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to process OMR sheet")
        
        # Evaluate answers
        scores = omr_processor.evaluate_answers(detected_answers, answer_key)
        
        # Calculate total score
        total_score = sum(scores.values())
        
        # Create subject scores object
        subject_scores = SubjectScore(
            math=scores.get('math', 0),
            english=scores.get('english', 0),
            science=scores.get('science', 0),
            social=scores.get('social', 0),
            general=scores.get('general', 0)
        )
        
        # Save results to database
        save_success = db_manager.save_result(
            student_id=sanitized_student_id,
            subject_scores=subject_scores,
            total_score=total_score,
            exam_version=exam_version,
            processed_image_path=str(processed_path),
            detected_answers=detected_answers,
            confidence_scores=confidence_scores
        )
        
        if not save_success:
            logger.warning("Failed to save results to database")
        
        # Cleanup uploaded file
        try:
            os.remove(upload_path)
        except Exception as e:
            logger.warning(f"Failed to cleanup uploaded file: {e}")
        
        return UploadSheetResponse(
            student_id=sanitized_student_id,
            subject_scores=subject_scores,
            total_score=total_score,
            exam_version=exam_version,
            status="success",
            message="OMR sheet processed successfully",
            processed_image_path=str(processed_path)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing OMR sheet: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# POST /upload-answer-key endpoint
@app.post("/upload-answer-key", response_model=AnswerKeyResponse)
async def upload_answer_key(answer_key: AnswerKeyUpload, api_key: str = Depends(verify_api_key)):
    """
    Upload/replace answer key for specific exam version
    """
    try:
        # Validate answer key structure
        required_subjects = ['math', 'english', 'science', 'social', 'general']
        
        for subject in required_subjects:
            if subject not in answer_key.answers:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Missing answers for subject: {subject}"
                )
            
            if len(answer_key.answers[subject]) != 20:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Subject {subject} must have exactly 20 answers"
                )
            
            # Validate answer choices
            valid_choices = {'A', 'B', 'C', 'D'}
            for answer in answer_key.answers[subject]:
                if answer not in valid_choices:
                    raise HTTPException(
                        status_code=400, 
                        detail=f"Invalid answer '{answer}' in {subject}. Must be A, B, C, or D"
                    )
        
        # Save answer key to database
        success = db_manager.save_answer_key(answer_key.exam_version, answer_key.answers)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to save answer key")
        
        # Count answers per subject
        answer_count = {subject: len(answers) for subject, answers in answer_key.answers.items()}
        
        logger.info(f"Answer key saved for exam version {answer_key.exam_version}")
        
        return AnswerKeyResponse(
            exam_version=answer_key.exam_version,
            message="Answer key uploaded successfully",
            answer_count=answer_count
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading answer key: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# GET /results/{student_id} endpoint
@app.get("/results/{student_id}", response_model=StudentResult)
async def get_student_result(student_id: str):
    """
    Fetch results for a specific student
    """
    try:
        result = db_manager.get_student_result(student_id)
        
        if not result:
            raise HTTPException(status_code=404, detail=f"No results found for student {student_id}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching student result: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# GET /results endpoint
@app.get("/results", response_model=List[StudentResult])
async def get_all_results(
    exam_version: Optional[int] = None,
    subject: Optional[str] = None,
    min_subject_score: Optional[float] = None
):
    """
    Fetch all results with optional filters
    """
    try:
        # Validate filters
        if exam_version is not None and (exam_version < 1 or exam_version > 4):
            raise HTTPException(status_code=400, detail="Exam version must be between 1 and 4")
        
        if subject is not None:
            valid_subjects = ['math', 'english', 'science', 'social', 'general']
            if subject not in valid_subjects:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Invalid subject. Must be one of: {', '.join(valid_subjects)}"
                )
        
        results = db_manager.get_all_results(exam_version=exam_version, subject=subject, min_subject_score=min_subject_score)
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching results: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# GET /stats endpoint
@app.get("/stats", response_model=StatsResponse)
async def get_statistics():
    """
    Return aggregate statistics (avg per subject, topper, etc.)
    """
    try:
        stats = db_manager.get_statistics()
        return stats
        
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# GET /export-csv endpoint
@app.get("/export-csv")
async def export_results_csv(api_key: str = Depends(verify_api_key)):
    """
    Export all results as CSV
    """
    try:
        csv_content = db_manager.export_to_csv()
        
        if not csv_content:
            raise HTTPException(status_code=404, detail="No results available for export")
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"omr_results_{timestamp}.csv"
        
        def generate():
            yield csv_content
        
        return StreamingResponse(
            generate(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting CSV: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# GET /processed-image/{filename} endpoint
@app.get("/processed-image/{filename}")
async def get_processed_image(filename: str):
    """
    Serve processed images for audit
    """
    try:
        file_path = PROCESSED_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Processed image not found")
        
        async def generate():
            async with aiofiles.open(file_path, 'rb') as f:
                while chunk := await f.read(1024):
                    yield chunk
        
        return StreamingResponse(
            generate(),
            media_type="image/jpeg"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving processed image: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Not found", "details": str(exc.detail), "status_code": 404}
    )

@app.exception_handler(400)
async def bad_request_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"error": "Bad request", "details": str(exc.detail), "status_code": 400}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "details": str(exc.detail), "status_code": 500}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)