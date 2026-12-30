from sqlalchemy import DateTime
from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import JSONB
from uuid import UUID, uuid4
from datetime import datetime, timezone
from typing import Optional, Any


class Resume(SQLModel, table=True):
    __tablename__ = "resumes"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)

    title: str = Field(max_length=200)
    summary: Optional[str] = None
    location: Optional[str] = Field(default=None, max_length=200)
    linkedin_url: Optional[str] = Field(default=None, max_length=500)
    github_url: Optional[str] = Field(default=None, max_length=500)
    portfolio_url: Optional[str] = Field(default=None, max_length=500)

    experiences: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    education: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    skills: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    soft_skills: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    certifications: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    languages: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    projects: Optional[Any] = Field(default=None, sa_column=Column(JSONB))

    # Última análise de IA (denormalizada para acesso rápido)
    ai_analysis: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    ai_analysis_at: Optional[datetime] = Field(default=None, sa_type=DateTime(timezone=True))
    analysis_pending: bool = Field(default=False)

    pdf_path: Optional[str] = Field(default=None, max_length=500)

    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )
    updated_at: Optional[datetime] = Field(default=None, sa_type=DateTime(timezone=True))


class ResumeAnalysis(SQLModel, table=True):
    """Histórico de até 5 análises de IA por currículo."""

    __tablename__ = "resume_analyses"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    resume_id: UUID = Field(foreign_key="resumes.id", index=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)

    score: int = Field(ge=0, le=100)
    result: Any = Field(sa_column=Column(JSONB))

    analyzed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )
