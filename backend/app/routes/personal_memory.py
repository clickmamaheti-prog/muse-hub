"""Owner-level personal memory endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import User
from app.routes.deps import get_current_user
from app.schemas.common import Data, DeletedOut
from app.schemas.personal_memory import (
    PersonalMemoryCreate, PersonalMemoryListOut, PersonalMemoryOut, PersonalMemoryUpdate,
)
from app.services import personal_memory_service

router = APIRouter(
    prefix="/api/personal-memories", tags=["personal-memory"], dependencies=[Depends(get_current_user)]
)


@router.get("", response_model=Data[PersonalMemoryListOut])
def list_personal_memories(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    """Return all owner-level memories shared by every agent."""
    items = personal_memory_service.list_memories(db, owner_id=user.id)
    rows = [PersonalMemoryOut.model_validate(item) for item in items]
    return {"data": PersonalMemoryListOut(items=rows, total=len(rows))}


@router.post("", response_model=Data[PersonalMemoryOut], status_code=201)
def create_personal_memory(payload: PersonalMemoryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    """Add a durable owner preference or fact."""
    data = personal_memory_service.create_memory(db, payload, owner_id=user.id)
    return {"data": PersonalMemoryOut.model_validate(data)}


@router.patch("/{memory_id}", response_model=Data[PersonalMemoryOut])
def update_personal_memory(
    memory_id: int, payload: PersonalMemoryUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> dict:
    """Correct an owner memory in place."""
    data = personal_memory_service.update_memory(db, memory_id, payload, owner_id=user.id)
    return {"data": PersonalMemoryOut.model_validate(data)}


@router.delete("/{memory_id}", response_model=Data[DeletedOut])
def delete_personal_memory(memory_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    """Forget an owner memory."""
    personal_memory_service.delete_memory(db, memory_id, owner_id=user.id)
    return {"data": DeletedOut(id=memory_id)}
