"""Channel three-tier context endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import User
from app.routes.deps import get_current_user, require_admin
from app.services.ownership import owned_channel
from app.schemas.common import Data, DeletedOut
from app.schemas.context import (
    ContextBundleOut, ContextBurnRequest, ContextHistoryOut, ContextItemOut, ContextItemUpdate,
    ContextPinCreate, ContextSummarizeRequest,
)
from app.services import context_service, workspace_service

router = APIRouter(prefix="/api/channels", tags=["context"], dependencies=[Depends(get_current_user)])


@router.get("/{channel_id}/context", response_model=Data[ContextBundleOut])
def get_context(
    channel_id: int,
    thread_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
) -> dict:
    """Return the channel's Tier 1 memory, Tier 2 tasks and Tier 3 window."""
    owned_channel(db, user, channel_id)
    data = context_service.get_context(db, channel_id, thread_id)
    return {"data": ContextBundleOut.model_validate(data)}


@router.post("/{channel_id}/context", response_model=Data[ContextItemOut], status_code=201)
def pin_context(
    channel_id: int,
    payload: ContextPinCreate,
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
) -> dict:
    """Pin a human decision or fact into Tier 1 memory."""
    owned_channel(db, user, channel_id)
    data = context_service.pin_context(db, channel_id, payload)
    return {"data": ContextItemOut.model_validate(data)}


@router.patch("/{channel_id}/context/{item_id}", response_model=Data[ContextItemOut])
def update_context(
    channel_id: int, item_id: int, payload: ContextItemUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> dict:
    """Edit a pinned decision or fact in place."""
    owned_channel(db, user, channel_id)
    data = context_service.update_context_item(db, channel_id, item_id, payload)
    return {"data": ContextItemOut.model_validate(data)}


@router.post("/{channel_id}/context/summarize", response_model=Data[ContextItemOut])
def summarize_context(
    channel_id: int,
    payload: ContextSummarizeRequest | None = None,
    thread_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
) -> dict:
    """Regenerate the active thread summary immediately."""
    selected = payload.thread_id if payload is not None and payload.thread_id is not None else thread_id
    owned_channel(db, user, channel_id)
    data = context_service.summarize_thread_now(db, channel_id, selected)
    return {"data": ContextItemOut.model_validate(data)}


@router.get("/{channel_id}/context/history", response_model=Data[ContextHistoryOut])
def context_history(
    channel_id: int,
    thread_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
) -> dict:
    """List historical thread summaries newest first."""
    owned_channel(db, user, channel_id)
    items = context_service.list_summary_history(db, channel_id, thread_id)
    return {"data": ContextHistoryOut(items=[ContextItemOut.model_validate(item) for item in items], total=len(items))}


@router.post("/{channel_id}/context/burn-memory", response_model=Data[dict])
def burn_channel_memory(
    channel_id: int,
    payload: ContextBurnRequest,
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
) -> dict:
    """Safely append selected memories/summary into target Muse VMs' MEMORY.md or USER.md."""
    owned_channel(db, user, channel_id)
    result = workspace_service.burn_channel_memory_to_vms(
        db, channel_id, payload.item_ids, payload.include_summary, payload.agent_ids,
        payload.target_file, payload.backup_before_burn,
    )
    return {"data": result}


@router.delete("/{channel_id}/context/{item_id}", response_model=Data[DeletedOut])
def delete_context(channel_id: int, item_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    """Remove an outdated memory item from the channel."""
    owned_channel(db, user, channel_id)
    context_service.delete_context_item(db, channel_id, item_id)
    return {"data": DeletedOut(id=item_id)}
