from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.goal import Goal
from app.models.goal_progress import GoalProgress
from app.schemas.goal import GoalCreate, GoalUpdate, GoalResponse
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import decode_token
from fastapi.security import OAuth2PasswordBearer
from typing import List
from datetime import date

router = APIRouter(prefix="/goals", tags=["goals"])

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

@router.post("/")
def create_goal(goal: GoalCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_goal = Goal(
        user_id=current_user.id,
        title=goal.title,
        description=goal.description,
        type=goal.type,
        target_value=goal.target_value,
        current_value=0,
        start_date=goal.start_date,
        end_date=goal.end_date,
        completed=False
    )
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    
    # Convert UUIDs to strings manually
    goal_dict = {
        "id": str(db_goal.id),
        "user_id": str(db_goal.user_id),
        "title": db_goal.title,
        "description": db_goal.description,
        "type": db_goal.type,
        "target_value": db_goal.target_value,
        "current_value": db_goal.current_value,
        "start_date": db_goal.start_date,
        "end_date": db_goal.end_date,
        "completed": db_goal.completed,
        "created_at": db_goal.created_at,
        "updated_at": db_goal.updated_at,
        "progress_history": []
    }
    
    return goal_dict

@router.get("/")
def list_goals(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    goals = db.query(Goal).filter(Goal.user_id == current_user.id).order_by(Goal.created_at.desc()).all()
    
    # Convert UUIDs to strings manually to avoid Pydantic validation errors
    goals_data = []
    for goal in goals:
        goal_dict = {
            "id": str(goal.id),
            "user_id": str(goal.user_id),
            "title": goal.title,
            "description": goal.description,
            "type": goal.type,
            "target_value": goal.target_value,
            "current_value": goal.current_value,
            "start_date": goal.start_date,
            "end_date": goal.end_date,
            "completed": goal.completed,
            "created_at": goal.created_at,
            "updated_at": goal.updated_at,
            "progress_history": []
        }
        goals_data.append(goal_dict)
    
    return goals_data

@router.put("/{goal_id}")
def update_goal(goal_id: str, goal: GoalUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_goal = db.query(Goal).filter(Goal.id == goal_id, Goal.user_id == current_user.id).first()
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    for field, value in goal.dict(exclude_unset=True).items():
        setattr(db_goal, field, value)
    db.commit()
    db.refresh(db_goal)
    
    # Convert UUIDs to strings manually
    goal_dict = {
        "id": str(db_goal.id),
        "user_id": str(db_goal.user_id),
        "title": db_goal.title,
        "description": db_goal.description,
        "type": db_goal.type,
        "target_value": db_goal.target_value,
        "current_value": db_goal.current_value,
        "start_date": db_goal.start_date,
        "end_date": db_goal.end_date,
        "completed": db_goal.completed,
        "created_at": db_goal.created_at,
        "updated_at": db_goal.updated_at,
        "progress_history": []
    }
    
    return goal_dict

@router.delete("/{goal_id}")
def delete_goal(goal_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_goal = db.query(Goal).filter(Goal.id == goal_id, Goal.user_id == current_user.id).first()
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    db.delete(db_goal)
    db.commit()
    return {"detail": "Goal deleted"}

@router.post("/{goal_id}/progress")
def add_goal_progress(
    goal_id: str, 
    amount: int, 
    notes: str = None,
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """Add progress to a goal"""
    db_goal = db.query(Goal).filter(Goal.id == goal_id, Goal.user_id == current_user.id).first()
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    # Create progress entry
    progress = GoalProgress(
        goal_id=goal_id,
        user_id=current_user.id,
        amount=amount,
        notes=notes
    )
    db.add(progress)
    
    # Update goal's current value
    db_goal.current_value += amount
    
    # Check if goal is completed
    if db_goal.target_value and db_goal.current_value >= db_goal.target_value:
        db_goal.completed = True
    
    db.commit()
    db.refresh(db_goal)
    
    return {"detail": "Progress added", "goal": db_goal} 