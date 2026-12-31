from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Literal

class SummaryBrief(BaseModel):
    """One row in a list: just enough to choose a document"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    file_name: str
    specialty: str | None
    condition_name: str | None
    discharge_diagnosis: str | None
    
    
class SummaryPage(BaseModel):
    """A page of results plust the total, so the frontend can show page 2 of 23"""
    total: int
    skip: int
    limit: int
    items: list[SummaryBrief]
    

class SummaryDetail(SummaryBrief):
    """The Whole document, section by section"""
    history: str | None
    physical_examination: str | None
    diagnostic_studies: str | None
    treatment: str | None
    medications: str | None
    surgical_intervention: str | None
    post_operative_care: str | None
    hospital_course: str | None
    discharge_medications: str | None
    discharge_instructions: str | None
    follow_up: str | None
    prognosis: str | None
    discharge_summary: str | None
    other_sections: str | None
    inferred_columns: str | None
    
class SpecialtyCount(BaseModel):
    specialty: str
    count: int
    
class Stats(BaseModel):
    total_documents: int
    by_specialty: list[SpecialtyCount]
    section_coverage: dict[str, int]
    
class ShareLinkCreated(BaseModel):
    id: int
    summary_id: int
    url: str
    expires_at: datetime
    
class PatientView(BaseModel):
    """Decides what patient will see: Document/Error/Expiry/revoked"""
    expires_at: datetime
    document: SummaryDetail
    

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)


class ChatReply(BaseModel):
    reply: str
    
class VoiceSessionCreated(BaseModel):
    voice_session_id : str
    expires_at: datetime
    
class VoiceChatRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    messages: list[dict]
    elevenlabs_extra_body: dict | None = None
    
class VoicecSessionCreated(BaseModel):
    voice_session_id: str
    conversation_token: str
    expires_at: datetime
    
