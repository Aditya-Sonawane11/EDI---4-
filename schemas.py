from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

# User Schemas
class UserCreate(BaseModel):
    name: str
    email: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime
    class Config:
        from_attributes = True

# Interview Session Schemas
class SessionStart(BaseModel):
    user_id: int
    resume_id: Optional[int] = None
    job_role: str = "Software Engineer"
    difficulty: str = "Medium"
    rounds: Optional[List[str]] = ["RESUME", "APTITUDE", "TECHNICAL", "CODING", "HR"]

class SessionResponse(BaseModel):
    id: int
    user_id: int
    resume_id: Optional[int]
    job_role: str
    difficulty: str
    status: str
    current_round: str
    created_at: datetime
    class Config:
        from_attributes = True

# Chat history
class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    round_name: str
    speaker: str
    message_text: str
    created_at: datetime
    class Config:
        from_attributes = True

# Code submission
class CodeSubmissionCreate(BaseModel):
    problem_statement: str
    language: str
    candidate_code: str
    problem_id: Optional[str] = None

class CodeSubmissionResponse(BaseModel):
    id: int
    session_id: int
    problem_statement: str
    language: str
    candidate_code: str
    feedback: Optional[str]
    score: int
    test_cases_passed: Optional[int] = 0
    test_cases_total: Optional[int] = 0
    created_at: datetime
    class Config:
        from_attributes = True

# Evaluation Report
class ReportResponse(BaseModel):
    id: int
    session_id: int
    overall_score: float
    technical_accuracy: float
    communication_clarity: float
    confidence: float
    resume_consistency: float
    response_quality: float
    strengths: List[str]
    weaknesses: List[str]
    feedback_summary: str
    created_at: datetime
    class Config:
        from_attributes = True
