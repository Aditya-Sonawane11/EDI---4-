import datetime
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Float, JSON, Boolean
from sqlalchemy.orm import relationship
from backend.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    resumes = relationship("Resume", back_populates="user")
    sessions = relationship("InterviewSession", back_populates="user")


class Resume(Base):
    __tablename__ = "resumes"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(510), nullable=False)
    parsed_json = Column(JSON, nullable=True)
    # Resume scoring
    resume_score = Column(Float, nullable=True)           # 0-100
    resume_score_breakdown = Column(JSON, nullable=True)  # per-dimension scores
    resume_feedback = Column(JSON, nullable=True)         # strengths, weaknesses, suggestions
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    user = relationship("User", back_populates="resumes")
    sessions = relationship("InterviewSession", back_populates="resume")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=True)
    job_role = Column(String(100), default="Software Engineer")
    difficulty = Column(String(50), default="Medium")
    status = Column(String(50), default="PENDING")       # PENDING, ACTIVE, ROUND_COMPLETE, COMPLETED
    current_round = Column(String(50), default="RESUME")
    selected_rounds = Column(JSON, nullable=True)
    round_scores = Column(JSON, nullable=True)           # {"RESUME": {...}, "TECHNICAL": {...}}
    body_language_data = Column(JSON, nullable=True)     # posture/eye-contact samples from frontend
    voice_analytics = Column(JSON, nullable=True)        # filler words, pace, response lengths
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    user = relationship("User", back_populates="sessions")
    resume = relationship("Resume", back_populates="sessions")
    chats = relationship("ChatHistory", back_populates="session", cascade="all, delete-orphan")
    coding_submissions = relationship("CodingSubmission", back_populates="session", cascade="all, delete-orphan")
    evaluation = relationship("EvaluationReport", uselist=False, back_populates="session", cascade="all, delete-orphan")
    aptitude_mcq = relationship("AptitudeMCQ", uselist=False, back_populates="session", cascade="all, delete-orphan")


class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    round_name = Column(String(50), nullable=False)
    speaker = Column(String(20), nullable=False)         # INTERVIEWER, CANDIDATE
    message_text = Column(Text, nullable=False)
    audio_path = Column(String(510), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    session = relationship("InterviewSession", back_populates="chats")


class AptitudeMCQ(Base):
    __tablename__ = "aptitude_mcq"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    questions = Column(JSON, nullable=False)        # list of {id, question, options, correct_index, explanation}
    answers = Column(JSON, nullable=True)           # {question_id: selected_index}
    score = Column(Integer, nullable=True)          # 0-100
    correct_count = Column(Integer, nullable=True)
    total_count = Column(Integer, nullable=True)
    time_taken_seconds = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    session = relationship("InterviewSession", back_populates="aptitude_mcq")


class CodingSubmission(Base):
    __tablename__ = "coding_submissions"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    problem_id = Column(String(50), nullable=True)       # DSA problem identifier
    problem_statement = Column(Text, nullable=False)
    language = Column(String(50), nullable=False)
    candidate_code = Column(Text, nullable=False)
    # Judge0 execution results
    judge0_verdict = Column(String(100), nullable=True)  # Accepted, Wrong Answer, TLE, etc.
    judge0_stdout = Column(Text, nullable=True)
    judge0_stderr = Column(Text, nullable=True)
    test_cases_passed = Column(Integer, default=0)
    test_cases_total = Column(Integer, default=0)
    execution_time_ms = Column(Float, nullable=True)
    # LLM feedback on top of execution results
    feedback = Column(Text, nullable=True)
    score = Column(Integer, default=0)                   # 0-100
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    session = relationship("InterviewSession", back_populates="coding_submissions")


class EvaluationReport(Base):
    __tablename__ = "evaluation_reports"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False, unique=True)
    # Overall
    overall_score = Column(Float, default=0.0)
    # Per-round scores (mirrors round_scores on session for convenience)
    round_scores_snapshot = Column(JSON, nullable=True)
    # Core dimensions
    technical_accuracy = Column(Float, default=0.0)
    communication_clarity = Column(Float, default=0.0)
    confidence = Column(Float, default=0.0)
    resume_consistency = Column(Float, default=0.0)
    response_quality = Column(Float, default=0.0)
    # Body language (from MediaPipe samples)
    posture_score = Column(Float, nullable=True)
    eye_contact_score = Column(Float, nullable=True)
    body_language_feedback = Column(Text, nullable=True)
    # Voice analytics
    filler_word_count = Column(Integer, nullable=True)
    avg_response_length = Column(Float, nullable=True)
    voice_analytics_feedback = Column(Text, nullable=True)
    # Resume score (from resume upload)
    resume_score = Column(Float, nullable=True)
    resume_feedback_summary = Column(Text, nullable=True)
    # Narrative
    strengths = Column(JSON, nullable=True)
    weaknesses = Column(JSON, nullable=True)
    improvement_plan = Column(JSON, nullable=True)       # actionable steps
    feedback_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    session = relationship("InterviewSession", back_populates="evaluation")
