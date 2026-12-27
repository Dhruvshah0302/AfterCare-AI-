from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
import os
from datetime import timezone
from links import LINK_LIFETIME, VOICE_SESSION_LIFETIME, hash_token, new_token, utc_now
from chat import ask_llm, build_system_prompt

import schemas
from database import get_db
from models import SECTION_COLUMNS, DischargeSummary, ShareLink, VoiceSession

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
app = FastAPI(title="Discharge Summary Corpus API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "App is running"}


@app.get("/summaries", response_model=schemas.SummaryPage)
def list_summaries(
    specialty: str | None = None,
    condition: str | None = None,
    q: str | None = Query(default=None, description="search words anywhere in the text"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(DischargeSummary)
    if specialty:
        stmt = stmt.where(DischargeSummary.specialty == specialty)
    if condition:
        stmt = stmt.where(DischargeSummary.condition_name.like(f"%{condition}%"))
    if q:
        stmt = stmt.where(or_(
            DischargeSummary.clean_text.like(f"%{q}%"),
            DischargeSummary.discharge_diagnosis.like(f"%{q}%"),
        ))

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = db.scalars(stmt.order_by(DischargeSummary.id).offset(skip).limit(limit)).all()
    return {"total": total, "skip": skip, "limit": limit, "items": rows}


@app.get("/summaries/{summary_id}", response_model=schemas.SummaryDetail)
def get_summary(summary_id: int, db: Session = Depends(get_db)):
    summary = db.get(DischargeSummary, summary_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Discharge summary not found")
    return summary


@app.get("/summaries/{summary_id}/text", response_class=PlainTextResponse)
def get_summary_text(summary_id: int, db: Session = Depends(get_db)):
    summary = db.get(DischargeSummary, summary_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Discharge summary not found")
    return summary.clean_text


@app.get("/specialties", response_model=list[schemas.SpecialtyCount])
def list_specialties(db: Session = Depends(get_db)):
    stmt = (
        select(DischargeSummary.specialty, func.count().label("count"))
        .group_by(DischargeSummary.specialty)
        .order_by(func.count().desc())
    )
    return [{"specialty": s or "unknown", "count": c} for s, c in db.execute(stmt)]


@app.get("/stats", response_model=schemas.Stats)
def stats(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(DischargeSummary))
    # COUNT(column) counts only non-NULL values -> how many documents have each section
    counts = db.execute(
        select(*[func.count(getattr(DischargeSummary, c)) for c in SECTION_COLUMNS])
    ).one()
    return {
        "total_documents": total,
        "by_specialty": list_specialties(db),
        "section_coverage": dict(zip(SECTION_COLUMNS, counts)),
    }
    
@app.post(
    "/summaries/{summary_id}/share",
    response_model=schemas.ShareLinkCreated,
    status_code=201,
)
def create_share_link(summary_id: int, db: Session = Depends(get_db)):
    if db.get(DischargeSummary, summary_id) is None:
        raise HTTPException(status_code=404, detail="Discharge summary not found")

    now = utc_now()
    existing = db.scalar(
        select(ShareLink).where(
            ShareLink.summary_id == summary_id,
            ShareLink.revoked_at.is_(None),
            ShareLink.expires_at > now,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail=f"This summary already has an active link (valid until {existing.expires_at:%d %b %Y}).",
        )

    token = new_token()
    link = ShareLink(
        summary_id=summary_id,
        token_hash=hash_token(token),
        created_at=now,
        expires_at=now + LINK_LIFETIME,
    )
    db.add(link)
    db.commit()
    db.refresh(link)

    return {
        "id": link.id,
        "summary_id": summary_id,
        "url": f"{FRONTEND_URL}/p/{token}",
        "expires_at": link.expires_at.replace(tzinfo=timezone.utc),
    }


def get_valid_link(token: str, db: Session) -> ShareLink:
    link = db.scalar(select(ShareLink).where(ShareLink.token_hash == hash_token(token)))
    if link is None: 
        raise HTTPException(status_code=404, detail="This link is not valid.")
    if link.revoked_at is not None:
        raise HTTPException(status_code=410, detail="This link has been cancelled.")
    if link.expires_at <= utc_now():
        raise HTTPException(status_code=410, detail="This link has expired.")
    return link


@app.get("/patient/{token}", response_model=schemas.PatientView)
def open_patient_link(token: str, db: Session = Depends(get_db)):
    link = get_valid_link(token, db)

    link.last_opened_at = utc_now()
    link.open_count += 1
    db.commit()

    return {
        "expires_at": link.expires_at.replace(tzinfo=timezone.utc),
        "document": link.summary,
    }
    
MAX_HISTORY = 20 

@app.post("/patient/{token}/chat", response_model=schemas.ChatReply)
def chat_with_summary(token:str, body:schemas.ChatRequest, db: Session = Depends(get_db)):
    link = get_valid_link(token, db)
    
    if body.messages[-1].role != "user":
        raise HTTPException(status_code = 422, detail = "The last message should be from user")
    history = [m.model_dump() for m in body.messages[-MAX_HISTORY:]]
    while history and history[0]["role"] != "user":
        history.pop(0)
    
    system = build_system_prompt(link.summary)
    
    try:
        reply = ask_llm(system, history)
    except Exception as exc:
        print(f"ask_llm failed: {exc!r}")
        raise HTTPException(status_code=503, detail= "The assistant is not available now. Please try later")
    
    return {"reply" : reply}
    
@app.post(
    "patient/{token}/voice_session",
    response_model=schemas.VoiceSessionCreated,
    status_code= 201,
)
def create_voice_session(token: str, db:Session = Depends(get_db)):
    link = get_valid_link(token, db)
    
    session_id = new_token()
    now = utc_now()
    expires_at = min(now + VOICE_SESSION_LIFETIME, link.expires_at)
    
    db.add(VoiceSession(
        link_id = link.id,
        session_hash = hash_token(session_id),
        created_at = now,
        expires_at = expires_at
    ))
    db.commit()
    
    return {
        "voice_session_id": session_id,
        "expires_at": expires_at.replace
    }