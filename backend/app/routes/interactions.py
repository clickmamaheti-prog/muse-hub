"""Admin interaction card endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import User
from app.realtime.hub import manager
from app.core.exceptions import NotFoundError
from app.models import InteractionRequest
from app.routes.deps import get_current_user
from app.services.ownership import owned_channel
from app.schemas.common import Data, Page
from app.schemas.interaction import InteractionOut, InteractionRespond, InteractionStatus
from app.services import interaction_service

router = APIRouter(prefix="/api/interactions", tags=["interactions"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=Data[Page[InteractionOut]])
def list_interactions(
    status: InteractionStatus | None = Query(default=None),
    channel_id: int | None = Query(default=None, gt=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    """List pending or historical interaction cards."""
    interaction_service.expire_stale(db)
    items, total = interaction_service.list_interactions(db, page, page_size, status, channel_id, owner_id=user.id)
    cards = [InteractionOut.model_validate(interaction_service.interaction_to_dict(item)) for item in items]
    return {"data": {"items": cards, "total": total, "page": page, "page_size": page_size}}


@router.post("/{interaction_id}/respond", response_model=Data[InteractionOut])
async def respond_interaction(
    interaction_id: int,
    payload: InteractionRespond,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    """Approve, reject or continue a pending card and notify subscribers."""
    _row = db.get(InteractionRequest, interaction_id)
    if _row is None:
        raise NotFoundError("Kartu interaksi tidak ditemukan")
    owned_channel(db, user, _row.channel_id)
    interaction = interaction_service.respond_interaction(db, interaction_id, payload, user)
    data = InteractionOut.model_validate(interaction_service.interaction_to_dict(interaction))
    await manager.broadcast(
        interaction.channel_id,
        "interaction.resolved",
        {"interaction_id": interaction.id, "status": interaction.status, "action": payload.action,
         "agent_id": interaction.agent_id, "task_id": interaction.task_id,
         "decision_note": interaction.decision_note},
    )
    return {"data": data}
