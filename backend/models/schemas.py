from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
import uuid


# Auth Schemas
class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2)
    password: str = Field(..., min_length=8)
    role: str = Field(default="student")
    institution_name: Optional[str] = None

    @validator("role")
    def validate_role(cls, v):
        allowed = ["student", "institution", "admin"]
        if v not in allowed:
            raise ValueError(f"Role must be one of {allowed}")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: str


class UserOut(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Domain Schemas
class DomainOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    icon: Optional[str]

    class Config:
        from_attributes = True


class DomainSelect(BaseModel):
    domain_id: int


# Chat Schemas
class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    extracted_skills: List[str] = []
    extracted_domain: Optional[str] = None
    intent: Optional[str] = None


# Assessment Schemas
class QuestionOut(BaseModel):
    id: int
    question_text: str
    options: Optional[List[str]]
    difficulty: str
    points: int

    class Config:
        from_attributes = True


class AssessmentSubmit(BaseModel):
    domain_id: int
    answers: Dict[int, str]  # question_id -> answer


class AssessmentResult(BaseModel):
    score: float
    total_questions: int
    correct_answers: int
    percentage: float
    feedback: str


# Confidence Schemas
class ConfidenceInput(BaseModel):
    domain_id: int
    self_rating: int = Field(..., ge=1, le=10)


class ConfidenceResult(BaseModel):
    self_rating: int
    actual_score: float
    gap: float
    analysis: str
    is_overconfident: bool


# Recommendation Schemas
class RecommendationOut(BaseModel):
    role: str
    probability: float
    reasoning: Dict[str, Any]

    class Config:
        from_attributes = True


# Skill Gap Schemas
class SkillGapOut(BaseModel):
    domain: str
    missing_skills: List[str]
    weak_skills: List[Dict[str, Any]]
    recommendations: List[str]


# Roadmap Schemas
class RoadmapOut(BaseModel):
    role: str
    duration_weeks: int
    steps: List[Dict[str, Any]]
    resources: List[Dict[str, Any]]

    class Config:
        from_attributes = True


# Progress Schemas
class ProgressUpdate(BaseModel):
    roadmap_id: int
    completed_step_ids: List[int]


class ProgressOut(BaseModel):
    roadmap_id: int
    completion_pct: float
    completed_steps: List[int]


# Post Test Schemas
class PostTestSubmit(BaseModel):
    domain_id: int
    answers: Dict[int, str]


# Campaign Schemas
class CampaignCreate(BaseModel):
    title: str = Field(..., min_length=3)
    description: Optional[str] = None
    domain_id: int
    target_role: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class CampaignOut(BaseModel):
    id: uuid.UUID
    title: str
    description: Optional[str]
    domain_id: int
    target_role: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Dashboard Schemas
class StudentDashboard(BaseModel):
    user: UserOut
    domain: Optional[str]
    latest_score: Optional[float]
    skill_count: int
    recommendation: Optional[str]
    progress_pct: float
    campaigns: int


class InstitutionDashboard(BaseModel):
    total_students: int
    active_campaigns: int
    avg_score: float
    top_domains: List[str]
    recent_campaigns: List[CampaignOut]


class AdminDashboard(BaseModel):
    total_users: int
    total_institutions: int
    total_campaigns: int
    avg_score: float
    domain_distribution: Dict[str, int]
    recent_signups: int
