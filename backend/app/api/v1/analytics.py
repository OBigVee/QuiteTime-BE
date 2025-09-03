from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.session import Session as SessionModel
from app.models.user import User
from app.models.goal import Goal
from app.models.journal_entry import JournalEntry
from datetime import date, timedelta
from typing import List, Dict
from fastapi.security import OAuth2PasswordBearer
from app.core.security import decode_token

router = APIRouter(prefix="/analytics", tags=["analytics"])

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

@router.get("/heatmap/{year}")
def get_heatmap_data(year: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    start_date = date(year, 1, 1)
    end_date = date(year, 12, 31)
    sessions = db.query(SessionModel).filter(
        SessionModel.user_id == current_user.id,
        SessionModel.date >= start_date,
        SessionModel.date <= end_date
    ).all()
    # Aggregate by date
    data_by_date: Dict[date, Dict] = {}
    for s in sessions:
        d = s.date
        if d not in data_by_date:
            data_by_date[d] = {"total_minutes": 0, "session_count": 0}
        data_by_date[d]["total_minutes"] += s.duration or 0
        data_by_date[d]["session_count"] += 1
    # Build 365-day list
    results = []
    for i in range((end_date - start_date).days + 1):
        d = start_date + timedelta(days=i)
        total_minutes = data_by_date.get(d, {}).get("total_minutes", 0)
        session_count = data_by_date.get(d, {}).get("session_count", 0)
        # Intensity: 0 (none), 1 (1-10), 2 (11-30), 3 (31-60), 4 (61+)
        if total_minutes == 0:
            intensity = 0
        elif total_minutes <= 10:
            intensity = 1
        elif total_minutes <= 30:
            intensity = 2
        elif total_minutes <= 60:
            intensity = 3
        else:
            intensity = 4
        results.append({
            "date": d.isoformat(),
            "total_minutes": total_minutes,
            "session_count": session_count,
            "intensity_level": intensity
        })
    return results

@router.get("/dashboard")
def get_dashboard_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get dashboard statistics for the current user"""
    try:
        # Get today's sessions
        today = date.today()
        today_sessions = db.query(SessionModel).filter(
            SessionModel.user_id == current_user.id,
            SessionModel.date == today
        ).count()
        
        # Get active goals
        active_goals = db.query(Goal).filter(
            Goal.user_id == current_user.id,
            Goal.completed == False
        ).count()
        
        # Get journal entries count
        journal_entries = db.query(JournalEntry).filter(
            JournalEntry.user_id == current_user.id
        ).count()
        
        # Calculate current streak (consecutive days with sessions)
        current_streak = 0
        current_date = today
        
        while True:
            session_exists = db.query(SessionModel).filter(
                SessionModel.user_id == current_user.id,
                SessionModel.date == current_date
            ).first()
            
            if session_exists:
                current_streak += 1
                current_date -= timedelta(days=1)
            else:
                break
        
        # Get recent journal entries
        recent_journal_entries = db.query(JournalEntry).filter(
            JournalEntry.user_id == current_user.id
        ).order_by(JournalEntry.created_at.desc()).limit(5).all()
        
        # Get upcoming goals (not completed, with end dates)
        upcoming_goals = db.query(Goal).filter(
            Goal.user_id == current_user.id,
            Goal.completed == False,
            Goal.end_date.isnot(None)
        ).order_by(Goal.end_date.asc()).limit(5).all()
        
        return {
            "today_sessions": today_sessions,
            "active_goals": active_goals,
            "journal_entries": journal_entries,
            "current_streak": current_streak,
            "recent_journal_entries": [
                {
                    "id": str(entry.id),
                    "title": entry.title or "Untitled",
                    "created_at": entry.created_at.isoformat() if entry.created_at else None,
                    "experience_type": entry.experience_type
                }
                for entry in recent_journal_entries
            ],
            "upcoming_goals": [
                {
                    "id": str(goal.id),
                    "title": goal.title,
                    "type": goal.type,
                    "end_date": goal.end_date.isoformat() if goal.end_date else None,
                    "days_until_due": (goal.end_date - today).days if goal.end_date else None
                }
                for goal in upcoming_goals
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard data: {str(e)}") 