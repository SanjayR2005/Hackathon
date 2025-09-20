"""
Pydantic models for FastAPI OMR system
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

# Request Models
class UploadSheetRequest(BaseModel):
    student_id: str = Field(..., description="Student identifier")
    exam_version: int = Field(..., ge=1, le=4, description="Exam version (1-4)")

class AnswerKeyUpload(BaseModel):
    exam_version: int = Field(..., ge=1, le=4, description="Exam version (1-4)")
    answers: Dict[str, List[str]] = Field(..., description="Subject-wise answer keys")
    # Format: {"math": ["A", "B", "C", ...], "english": ["B", "A", "D", ...], ...}

class ResultsFilter(BaseModel):
    exam_version: Optional[int] = Field(None, ge=1, le=4, description="Filter by exam version")
    subject: Optional[str] = Field(None, description="Filter by subject")

# Response Models
class SubjectScore(BaseModel):
    math: float = Field(..., description="Mathematics score out of 20")
    english: float = Field(..., description="English score out of 20")
    science: float = Field(..., description="Science score out of 20")
    social: float = Field(..., description="Social Studies score out of 20")
    general: float = Field(..., description="General Knowledge score out of 20")

class StudentResult(BaseModel):
    student_id: str
    subject_scores: SubjectScore
    total_score: float = Field(..., description="Total score out of 100")
    exam_version: int
    evaluation_timestamp: datetime
    processed_image_path: str
    status: str = Field(default="success", description="Processing status")

class UploadSheetResponse(BaseModel):
    student_id: str
    subject_scores: SubjectScore
    total_score: float
    exam_version: int
    status: str
    message: str
    processed_image_path: str

class AnswerKeyResponse(BaseModel):
    exam_version: int
    message: str
    answer_count: Dict[str, int]  # Number of answers per subject

class StatsResponse(BaseModel):
    total_students: int
    average_scores: SubjectScore
    average_total: float
    highest_score: float
    lowest_score: float
    topper_student_id: Optional[str]
    exam_versions_processed: List[int]
    subject_toppers: Dict[str, Dict[str, str]]  # {"math": {"student_id": "...", "score": "20"}}

class ErrorResponse(BaseModel):
    error: str
    details: Optional[str] = None
    status_code: int