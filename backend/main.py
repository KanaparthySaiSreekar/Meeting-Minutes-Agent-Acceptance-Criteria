"""FastAPI application for Meeting Minutes Agent."""
import json
import time
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List

from backend import models, schemas
from backend.database import engine, get_db
from backend.ai_service import AIService

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Meeting Minutes Agent API",
    description="API for managing meeting transcripts, summaries, and action items",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI service
ai_service = AIService()


# =============================================================================
# Meeting Endpoints
# =============================================================================

@app.post("/api/meetings", response_model=schemas.Meeting, status_code=status.HTTP_201_CREATED)
def create_meeting(meeting: schemas.MeetingCreate, db: Session = Depends(get_db)):
    """Create a new meeting with transcript."""
    if not meeting.transcript.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transcript cannot be empty"
        )

    if len(meeting.transcript) > 50000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transcript too long (max 50,000 characters)"
        )

    db_meeting = models.Meeting(
        title=meeting.title,
        transcript=meeting.transcript
    )
    db.add(db_meeting)
    db.commit()
    db.refresh(db_meeting)
    return db_meeting


@app.get("/api/meetings", response_model=List[schemas.Meeting])
def list_meetings(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all meetings."""
    meetings = db.query(models.Meeting).order_by(models.Meeting.created_at.desc()).offset(skip).limit(limit).all()
    return meetings


@app.get("/api/meetings/{meeting_id}", response_model=schemas.Meeting)
def get_meeting(meeting_id: int, db: Session = Depends(get_db)):
    """Get a specific meeting by ID."""
    meeting = db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


@app.put("/api/meetings/{meeting_id}", response_model=schemas.Meeting)
def update_meeting(meeting_id: int, meeting_update: schemas.MeetingUpdate, db: Session = Depends(get_db)):
    """Update a meeting."""
    db_meeting = db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()
    if not db_meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    if meeting_update.title is not None:
        db_meeting.title = meeting_update.title
    if meeting_update.transcript is not None:
        db_meeting.transcript = meeting_update.transcript

    db.commit()
    db.refresh(db_meeting)
    return db_meeting


@app.delete("/api/meetings/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meeting(meeting_id: int, db: Session = Depends(get_db)):
    """Delete a meeting and all associated action items."""
    db_meeting = db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()
    if not db_meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    db.delete(db_meeting)
    db.commit()
    return None


@app.post("/api/meetings/{meeting_id}/summarize", response_model=schemas.MeetingSummaryResponse)
def summarize_meeting(meeting_id: int, db: Session = Depends(get_db)):
    """
    Generate AI summary for a meeting.
    Extracts summary, decisions, action items, and agenda coverage.
    Creates action items in database.
    """
    # Get meeting
    db_meeting = db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()
    if not db_meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    # Track time for performance requirement (≤6 seconds)
    start_time = time.time()

    try:
        # Generate summary using AI
        result = ai_service.summarize_meeting(db_meeting.transcript)

        # Save summary and decisions to meeting
        db_meeting.summary = result["summary"]
        db_meeting.decisions = json.dumps(result["decisions"])
        db_meeting.agenda_coverage = result.get("agenda_coverage", "no agenda provided")

        # Create action items
        created_action_items = []
        for item_data in result["action_items"]:
            action_item = models.ActionItem(
                meeting_id=meeting_id,
                description=item_data["description"],
                owner=item_data.get("owner"),
                due_hint=item_data.get("due_hint")
            )
            db.add(action_item)
            created_action_items.append(schemas.ActionItemBase(
                description=item_data["description"],
                owner=item_data.get("owner"),
                due_hint=item_data.get("due_hint")
            ))

        db.commit()

        elapsed_time = time.time() - start_time
        print(f"Summarization completed in {elapsed_time:.2f} seconds")

        return schemas.MeetingSummaryResponse(
            summary=result["summary"],
            decisions=result["decisions"],
            action_items=created_action_items,
            agenda_coverage=result.get("agenda_coverage")
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to process transcript: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Summarization failed: {str(e)}"
        )


# =============================================================================
# Action Item Endpoints
# =============================================================================

@app.post("/api/action-items", response_model=schemas.ActionItem, status_code=status.HTTP_201_CREATED)
def create_action_item(action_item: schemas.ActionItemCreate, db: Session = Depends(get_db)):
    """Create a new action item."""
    # Verify meeting exists
    meeting = db.query(models.Meeting).filter(models.Meeting.id == action_item.meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    db_action_item = models.ActionItem(
        meeting_id=action_item.meeting_id,
        description=action_item.description,
        owner=action_item.owner,
        due_hint=action_item.due_hint
    )
    db.add(db_action_item)
    db.commit()
    db.refresh(db_action_item)
    return db_action_item


@app.get("/api/action-items", response_model=List[schemas.ActionItem])
def list_action_items(meeting_id: int = None, db: Session = Depends(get_db)):
    """List all action items, optionally filtered by meeting."""
    query = db.query(models.ActionItem)
    if meeting_id:
        query = query.filter(models.ActionItem.meeting_id == meeting_id)
    action_items = query.order_by(models.ActionItem.created_at.desc()).all()
    return action_items


@app.get("/api/action-items/{action_item_id}", response_model=schemas.ActionItem)
def get_action_item(action_item_id: int, db: Session = Depends(get_db)):
    """Get a specific action item by ID."""
    action_item = db.query(models.ActionItem).filter(models.ActionItem.id == action_item_id).first()
    if not action_item:
        raise HTTPException(status_code=404, detail="Action item not found")
    return action_item


@app.put("/api/action-items/{action_item_id}", response_model=schemas.ActionItem)
def update_action_item(action_item_id: int, action_item_update: schemas.ActionItemUpdate, db: Session = Depends(get_db)):
    """Update an action item (including marking as done/not done)."""
    db_action_item = db.query(models.ActionItem).filter(models.ActionItem.id == action_item_id).first()
    if not db_action_item:
        raise HTTPException(status_code=404, detail="Action item not found")

    if action_item_update.description is not None:
        db_action_item.description = action_item_update.description
    if action_item_update.owner is not None:
        db_action_item.owner = action_item_update.owner
    if action_item_update.due_hint is not None:
        db_action_item.due_hint = action_item_update.due_hint
    if action_item_update.is_done is not None:
        db_action_item.is_done = action_item_update.is_done

    db.commit()
    db.refresh(db_action_item)
    return db_action_item


@app.patch("/api/action-items/{action_item_id}/toggle", response_model=schemas.ActionItem)
def toggle_action_item(action_item_id: int, db: Session = Depends(get_db)):
    """Toggle action item done status."""
    db_action_item = db.query(models.ActionItem).filter(models.ActionItem.id == action_item_id).first()
    if not db_action_item:
        raise HTTPException(status_code=404, detail="Action item not found")

    db_action_item.is_done = not db_action_item.is_done
    db.commit()
    db.refresh(db_action_item)
    return db_action_item


@app.delete("/api/action-items/{action_item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_action_item(action_item_id: int, db: Session = Depends(get_db)):
    """Delete an action item."""
    db_action_item = db.query(models.ActionItem).filter(models.ActionItem.id == action_item_id).first()
    if not db_action_item:
        raise HTTPException(status_code=404, detail="Action item not found")

    db.delete(db_action_item)
    db.commit()
    return None


# =============================================================================
# Health Check
# =============================================================================

@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Meeting Minutes Agent"}


# Mount static files for frontend (served at root)
try:
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
except RuntimeError:
    # Frontend directory doesn't exist yet
    pass
