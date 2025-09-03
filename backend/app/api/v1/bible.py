from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.bible_reading import BibleReadingLog, Base
from app.schemas.bible_reading import BibleReadingLogCreate, BibleReadingLogResponse
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import decode_token
from fastapi.security import OAuth2PasswordBearer
from typing import List
from datetime import date

router = APIRouter(prefix="/bible", tags=["bible"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Invalid authentication")
    user = db.query(User).filter(User.id == payload["sub"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/reading-log", response_model=BibleReadingLogResponse)
def log_bible_reading(log: BibleReadingLogCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_log = BibleReadingLog(
        user_id=current_user.id,
        date=log.date,
        book=log.book,
        chapter=log.chapter,
        verse_start=log.verse_start,
        verse_end=log.verse_end,
        plan_name=log.plan_name
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

@router.get("/reading-log", response_model=List[BibleReadingLogResponse])
def get_bible_reading_logs(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logs = db.query(BibleReadingLog).filter(BibleReadingLog.user_id == current_user.id).order_by(BibleReadingLog.date.desc()).all()
    return logs 