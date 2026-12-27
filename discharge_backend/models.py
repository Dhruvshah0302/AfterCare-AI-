from sqlalchemy import String, Text, DateTime, ForeignKey, CHAR, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from database import Base

SECTION_COLUMNS = [
    "history", "physical_examination", "diagnostic_studies", "discharge_diagnosis",
    "treatment", "medications", "surgical_intervention", "post_operative_care",
    "hospital_course", "discharge_medications", "discharge_instructions",
    "follow_up", "prognosis", "discharge_summary",
]


class DischargeSummary(Base):
    __tablename__ = "discharge_summaries"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    file_name: Mapped[str] = mapped_column(String(255))
    specialty: Mapped[str | None] = mapped_column(String(50))
    condition_name: Mapped[str | None] = mapped_column(String(100))
    history: Mapped[str | None] = mapped_column(Text)
    physical_examination: Mapped[str | None] = mapped_column(Text)
    diagnostic_studies: Mapped[str | None] = mapped_column(Text)
    discharge_diagnosis: Mapped[str | None] = mapped_column(Text)
    treatment: Mapped[str | None] = mapped_column(Text)
    medications: Mapped[str | None] = mapped_column(Text)
    surgical_intervention: Mapped[str | None] = mapped_column(Text)
    post_operative_care: Mapped[str | None] = mapped_column(Text)
    hospital_course: Mapped[str | None] = mapped_column(Text)
    discharge_medications: Mapped[str | None] = mapped_column(Text)
    discharge_instructions: Mapped[str | None] = mapped_column(Text)
    follow_up: Mapped[str | None] = mapped_column(Text)
    prognosis: Mapped[str | None] = mapped_column(Text)
    discharge_summary: Mapped[str | None] = mapped_column(Text)

    other_sections: Mapped[str | None] = mapped_column(Text)
    inferred_columns: Mapped[str | None] = mapped_column(String(255))
    clean_text: Mapped[str] = mapped_column(Text)


class ShareLink(Base):
    """A link that lets one patient open one discharge summary until it expires """
    __tablename__ = "share_links"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    summary_id: Mapped[int] = mapped_column(ForeignKey("discharge_summaries.id"))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_opened_at: Mapped[datetime | None] = mapped_column(DateTime)
    open_count: Mapped[int] = mapped_column(default=0)
    
    summary: Mapped["DischargeSummary"] = relationship()

class VoiceSession(Base):
    __tablename__ = "voice_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    link_id: Mapped[int] = mapped_column(ForeignKey("share_links.id", ondelete="CASCADE"))
    session_hash: Mapped[str] = mapped_column(CHAR(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    expires_at: Mapped[datetime] = mapped_column(DateTime)

    link: Mapped["ShareLink"] = relationship()
    
    