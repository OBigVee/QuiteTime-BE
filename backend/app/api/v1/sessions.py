from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.session import SessionCreate, SessionResponse
from app.models.session import Session as SessionModel
from app.core.database import SessionLocal
from app.models.user import User
from typing import List
from fastapi.security import OAuth2PasswordBearer
from app.core.security import decode_token

router = APIRouter(prefix="/sessions", tags=["sessions"])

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

@router.post("/create", response_model=SessionResponse)
def create_session(session: SessionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_session = SessionModel(
        user_id=current_user.id,
        date=session.date,
        start_time=session.start_time,
        end_time=session.end_time,
        duration=session.duration,
        category=session.category,
        notes=session.notes
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

@router.get("/list", response_model=List[SessionResponse])
def list_sessions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sessions = db.query(SessionModel).filter(SessionModel.user_id == current_user.id).order_by(SessionModel.date.desc()).all()
    return sessions 