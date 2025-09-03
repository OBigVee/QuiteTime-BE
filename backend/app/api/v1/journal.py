from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.schemas.journal import JournalEntryCreate, JournalEntryResponse
from app.models.journal_entry import JournalEntry as JournalEntryModel
from app.core.database import SessionLocal
from app.models.user import User
from typing import List, Optional
from fastapi.security import OAuth2PasswordBearer
from app.core.security import decode_token
import os
import shutil
from datetime import datetime
import boto3

router = APIRouter(prefix="/journal", tags=["journal"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_S3_BUCKET = os.getenv("AWS_S3_BUCKET")
AWS_S3_REGION = os.getenv("AWS_S3_REGION")

s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_S3_REGION,
)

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
def create_journal_entry(
    title: Optional[str] = Form(None),
    content: str = Form(...),
    experience_type: Optional[str] = Form(None),
    date: str = Form(...),
    tags: Optional[str] = Form(None),
    files: Optional[List[UploadFile]] = File(None),
    audio: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    attachments = []
    if files:
        for file in files:
            filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{file.filename}"
            file_path = os.path.join(UPLOAD_DIR, filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            attachments.append({
                "filename": file.filename,
                "url": f"/uploads/{filename}",
                "content_type": file.content_type
            })
    audio_url = None
    if audio:
        s3_key = f"audio/{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{audio.filename}"
        s3.upload_fileobj(audio.file, AWS_S3_BUCKET, s3_key, ExtraArgs={"ContentType": audio.content_type})
        audio_url = f"https://{AWS_S3_BUCKET}.s3.{AWS_S3_REGION}.amazonaws.com/{s3_key}"
    db_entry = JournalEntryModel(
        user_id=current_user.id,
        session_id=None,
        title=title,
        content=content,
        experience_type=experience_type,
        date=date,
        tags=[t.strip() for t in tags.split(",") if t.strip()] if tags else [],
        attachments=attachments,
        audio_url=audio_url
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Convert UUIDs to strings manually
    entry_dict = {
        "id": str(db_entry.id),
        "user_id": str(db_entry.user_id),
        "session_id": str(db_entry.session_id) if db_entry.session_id else None,
        "title": db_entry.title,
        "content": db_entry.content,
        "experience_type": db_entry.experience_type,
        "date": db_entry.date,
        "tags": db_entry.tags,
        "attachments": db_entry.attachments,
        "created_at": db_entry.created_at,
        "updated_at": db_entry.updated_at
    }
    
    return entry_dict

@router.get("/")
def list_journal_entries(
    search: Optional[str] = None,
    experience_type: Optional[str] = None,
    sort_by: Optional[str] = "date",
    sort_order: Optional[str] = "desc",
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    tags: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(JournalEntryModel).filter(JournalEntryModel.user_id == current_user.id)
    
    # Apply search filter
    if search:
        search_term = f"%{search}%"
        from sqlalchemy import or_
        query = query.filter(
            or_(
                JournalEntryModel.title.ilike(search_term),
                JournalEntryModel.content.ilike(search_term)
                # Note: Tags search removed due to SQLAlchemy complexity
            )
        )
    
    # Apply experience type filter
    if experience_type and experience_type != "all":
        query = query.filter(JournalEntryModel.experience_type == experience_type)
    
    # Apply date range filter
    if date_from:
        try:
            from datetime import datetime
            date_from_obj = datetime.strptime(date_from, "%Y-%m-%d").date()
            query = query.filter(JournalEntryModel.date >= date_from_obj)
        except ValueError:
            # If date format is invalid, skip this filter
            pass
    if date_to:
        try:
            from datetime import datetime
            date_to_obj = datetime.strptime(date_to, "%Y-%m-%d").date()
            query = query.filter(JournalEntryModel.date <= date_to_obj)
        except ValueError:
            # If date format is invalid, skip this filter
            pass
    
    # Apply tags filter
    if tags:
        tag_list = [t.strip() for t in tags.split(",") if t.strip()]
        # Note: Tags filtering simplified to avoid SQLAlchemy complexity
        # For now, we'll filter tags in Python after querying
    
    # Apply sorting
    if sort_by == "title":
        if sort_order == "asc":
            query = query.order_by(JournalEntryModel.title.asc())
        else:
            query = query.order_by(JournalEntryModel.title.desc())
    elif sort_by == "created_at":
        if sort_order == "asc":
            query = query.order_by(JournalEntryModel.created_at.asc())
        else:
            query = query.order_by(JournalEntryModel.created_at.desc())
    elif sort_by == "experience_type":
        if sort_order == "asc":
            query = query.order_by(JournalEntryModel.experience_type.asc())
        else:
            query = query.order_by(JournalEntryModel.experience_type.desc())
    else:  # Default sort by date
        if sort_order == "asc":
            query = query.order_by(JournalEntryModel.date.asc())
        else:
            query = query.order_by(JournalEntryModel.date.desc())
    
    entries = query.all()
    
    # Debug logging
    print(f"DEBUG: Found {len(entries)} entries before filtering")
    if tags:
        print(f"DEBUG: Tags filter: {tags}")
        # Show what tags are actually in the database
        all_tags = set()
        for entry in entries:
            if entry.tags:
                all_tags.update([t.lower() for t in entry.tags])
        print(f"DEBUG: Available tags in database: {sorted(all_tags)}")
    
    # Apply tags filtering in Python (since SQLAlchemy tags filtering is complex)
    if tags:
        tag_list = [t.strip().lower() for t in tags.split(",") if t.strip()]
        if tag_list:  # Only filter if we have valid tags
            print(f"DEBUG: Processing tags: {tag_list}")
            entries = [
                entry for entry in entries 
                if entry.tags and any(
                    any(search_tag in entry_tag.lower() 
                        for search_tag in tag_list)
                    for entry_tag in entry.tags
                )
            ]
            print(f"DEBUG: After tags filtering: {len(entries)} entries")
    
    # Convert UUIDs to strings manually to avoid Pydantic validation errors
    entries_data = []
    for entry in entries:
        entry_dict = {
            "id": str(entry.id),
            "user_id": str(entry.user_id),
            "session_id": str(entry.session_id) if entry.session_id else None,
            "title": entry.title,
            "content": entry.content,
            "experience_type": entry.experience_type,
            "date": entry.date,
            "tags": entry.tags,
            "attachments": entry.attachments,
            "created_at": entry.created_at,
            "updated_at": entry.updated_at
        }
        entries_data.append(entry_dict)
    
    return entries_data

@router.put("/{entry_id}")
def update_journal_entry(
    entry_id: str,
    title: Optional[str] = Form(None),
    content: str = Form(...),
    experience_type: Optional[str] = Form(None),
    date: str = Form(...),
    tags: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    entry = db.query(JournalEntryModel).filter(
        JournalEntryModel.id == entry_id,
        JournalEntryModel.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    # Update fields
    if title is not None:
        entry.title = title
    if content is not None:
        entry.content = content
    if experience_type is not None:
        entry.experience_type = experience_type
    if date is not None:
        entry.date = date
    if tags is not None:
        entry.tags = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    
    entry.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(entry)
    
    # Convert UUIDs to strings manually
    entry_dict = {
        "id": str(entry.id),
        "user_id": str(entry.user_id),
        "session_id": str(entry.session_id) if entry.session_id else None,
        "title": entry.title,
        "content": entry.content,
        "experience_type": entry.experience_type,
        "date": entry.date,
        "tags": entry.tags,
        "attachments": entry.attachments,
        "created_at": entry.created_at,
        "updated_at": entry.updated_at
    }
    
    return entry_dict

@router.delete("/{entry_id}")
def delete_journal_entry(
    entry_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    entry = db.query(JournalEntryModel).filter(
        JournalEntryModel.id == entry_id,
        JournalEntryModel.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    db.delete(entry)
    db.commit()
    return {"detail": "Journal entry deleted"} 