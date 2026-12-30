from sqlalchemy import DateTime
from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import JSONB
from uuid import UUID, uuid4
from datetime import datetime, timezone
from typing import Optional, Any
from enum import Enum


class ApplicationStatus(str, Enum):
    applied = "applied"
    reviewing = "reviewing"
    interview = "interview"
    offer = "offer"
    hired = "hired"
    rejected = "rejected"
    withdrawn = "withdrawn"


class InterviewType(str, Enum):
    hr = "hr"
    technical = "technical"
    case = "case"
    panel = "panel"
    final = "final"


class Application(SQLModel, table=True):
    __tablename__ = "applications"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    job_id: Optional[UUID] = Field(default=None, foreign_key="jobs.id")

    status: ApplicationStatus = Field(default=ApplicationStatus.applied, index=True)
    applied_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )
    interview_at: Optional[datetime] = Field(default=None, sa_type=DateTime(timezone=True))
    interview_type: Optional[InterviewType] = None

    offer_value: Optional[int] = None

    rejection_stage: Optional[ApplicationStatus] = None
    rejection_reason: Optional[str] = None
    rejection_perceived: Optional[str] = None

    notes: Optional[str] = None

    # Histórico imutável de mudanças de status (append-only)
    history: Optional[Any] = Field(default=None, sa_column=Column(JSONB))

    updated_at: Optional[datetime] = Field(default=None, sa_type=DateTime(timezone=True))
