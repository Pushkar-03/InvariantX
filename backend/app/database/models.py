"""SQLAlchemy ORM models for InvariantX.

Privacy & Storage Policy:
Complete submitted source code is NOT stored permanently in SQLite.
Only structured AST statistics, bounded line-range evidence snippets,
review metadata, findings, and agent execution records are persisted.
"""

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ReviewModel(Base):
    """Persisted code review metadata and summary."""

    __tablename__ = "reviews"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    language: Mapped[str] = mapped_column(String(32), nullable=False, default="python")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    processing_duration: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    code_statistics: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    review_summary: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    business_requirements: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    findings: Mapped[List["FindingModel"]] = relationship(
        "FindingModel",
        back_populates="review",
        cascade="all, delete-orphan",
        order_by="FindingModel.id",
    )
    agent_executions: Mapped[List["AgentExecutionModel"]] = relationship(
        "AgentExecutionModel",
        back_populates="review",
        cascade="all, delete-orphan",
        order_by="AgentExecutionModel.id",
    )


class FindingModel(Base):
    """Persisted observation/finding from a code review."""

    __tablename__ = "findings"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    review_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("reviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    priority: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    start_line: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    end_line: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendation: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    verification_status: Mapped[str] = mapped_column(String(64), nullable=False, default="Observed")
    relevant_requirement: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    review: Mapped["ReviewModel"] = relationship("ReviewModel", back_populates="findings")


class AgentExecutionModel(Base):
    """Persisted execution record for each specialized agent."""

    __tablename__ = "agent_executions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    review_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("reviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    agent_name: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Pending")
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    execution_duration: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    review: Mapped["ReviewModel"] = relationship("ReviewModel", back_populates="agent_executions")
