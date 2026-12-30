from sqlalchemy import DateTime, UniqueConstraint, func
from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import JSONB
from uuid import UUID, uuid4
from datetime import datetime, timedelta, timezone
from typing import Optional, Any
from enum import Enum


class Platform(str, Enum):
    indeed = "indeed"
    catho = "catho"
    infojobs = "infojobs"
    vagas_com = "vagas_com"
    linkedin = "linkedin"
    gupy = "gupy"
    glassdoor = "glassdoor"
    manual = "manual"


class WorkModel(str, Enum):
    remote = "remote"
    hybrid = "hybrid"
    onsite = "onsite"
    not_specified = "not_specified"


class Job(SQLModel, table=True):
    __tablename__ = "jobs"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    platform: Platform
    external_id: Optional[str] = Field(default=None, max_length=500)
    content_hash: str = Field(max_length=64, unique=True, index=True)

    title: str = Field(max_length=300)
    company: str = Field(max_length=300)
    description: Optional[str] = None
    requirements: Optional[str] = None
    location: Optional[str] = Field(default=None, max_length=300)
    work_model: WorkModel = Field(default=WorkModel.not_specified)
    salary_range: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    url: str = Field(max_length=1000)
    published_at: Optional[datetime] = Field(default=None, sa_type=DateTime(timezone=True))
    scraped_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )
    # Última captação em que a vaga apareceu; base do expurgo
    last_seen_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={"server_default": func.now()},
    )
    is_active: bool = Field(default=True)


class JobMatch(SQLModel, table=True):
    __tablename__ = "job_matches"
    __table_args__ = (UniqueConstraint("user_id", "job_id", "resume_id"),)

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    job_id: UUID = Field(foreign_key="jobs.id", index=True)
    resume_id: UUID = Field(foreign_key="resumes.id")

    score: int = Field(ge=0, le=100)
    matching_skills: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    missing_skills_critical: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    missing_skills_optional: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    differentials: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    suggestions: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    should_apply: Optional[bool] = None
    recommendation: Optional[str] = None

    analyzed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )
    expires_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc) + timedelta(hours=48),
        sa_type=DateTime(timezone=True),
    )


class JobSource(SQLModel, table=True):
    __tablename__ = "job_sources"
    __table_args__ = (UniqueConstraint("user_id", "platform"),)

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    platform: Platform
    enabled: bool = Field(default=True)
    credentials_encrypted: Optional[str] = None
    frequency_hours: int = Field(default=12)
    last_scraped_at: Optional[datetime] = Field(default=None, sa_type=DateTime(timezone=True))
    last_error: Optional[str] = None


class SearchConfig(SQLModel, table=True):
    __tablename__ = "search_configs"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    name: str = Field(max_length=200, default="Principal")
    is_active: bool = Field(default=True)

    target_roles: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    locations: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    work_models: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    salary_min: Optional[int] = None
    seniority_levels: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    keywords_include: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    keywords_exclude: Optional[Any] = Field(default=None, sa_column=Column(JSONB))

    alert_email: bool = Field(default=False)
    alert_min_score: int = Field(default=70)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )
    updated_at: Optional[datetime] = Field(default=None, sa_type=DateTime(timezone=True))
