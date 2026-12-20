"""Admin routes and RFB WebSocket proxy for live Meta Muse VM browser viewing and takeover."""

import asyncio

from fastapi import APIRouter, Depends, Query, WebSocket
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import User
from app.routes.deps import get_current_user
from app.services.ownership import owned_agent
from app.services import vm_screen_bridge, vm_screen_service

router = APIRouter(tags=["vm-screen"])


class ReleaseIn(BaseModel):
    close_browser: bool = False


class ClipboardPasteIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


@router.post("/api/agents/{agent_id}/vm-screen/start")
async def start_vm_screen(
    agent_id: int,
    task_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Attach to or wake up a Meta Muse VM browser task and issue a noVNC stream URL."""
    owned_agent(db, user, agent_id)
    return {"data": await asyncio.to_thread(vm_screen_service.start_screen, db, agent_id, task_id)}


@router.get("/api/agents/{agent_id}/vm-screen/status")
async def vm_screen_status(agent_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Fetch current VM browser ownership and active URL."""
    owned_agent(db, user, agent_id)
    return {"data": await asyncio.to_thread(vm_screen_service.get_screen_status, db, agent_id)}


@router.post("/api/agents/{agent_id}/vm-screen/takeover")
async def takeover_vm_screen(agent_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Take interactive mouse/keyboard control of the Muse VM browser."""
    owned_agent(db, user, agent_id)
    return {"data": await asyncio.to_thread(vm_screen_service.takeover_screen, db, agent_id)}


@router.post("/api/agents/{agent_id}/vm-screen/release")
async def release_vm_screen(
    agent_id: int,
    payload: ReleaseIn = ReleaseIn(),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Release control back to Muse (optionally closing the browser task)."""
    owned_agent(db, user, agent_id)
    return {
        "data": await asyncio.to_thread(
            vm_screen_service.release_screen, db, agent_id, payload.close_browser
        )
    }


@router.post("/api/agents/{agent_id}/vm-screen/clipboard")
async def paste_vm_clipboard(
    agent_id: int,
    payload: ClipboardPasteIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Send UTF-8 text into the Muse VM browser clipboard for easy Ctrl+V."""
    owned_agent(db, user, agent_id)
    return {"data": await asyncio.to_thread(vm_screen_service.paste_clipboard, db, agent_id, payload.text)}


@router.websocket("/api/vm-screen/ws/{session_token}")
async def vm_screen_rfb_ws(websocket: WebSocket, session_token: str):
    """Token-gated binary RFB WebSocket bridged directly to Meta Muse's VM websockify."""
    session = vm_screen_service.get_session_by_token(session_token)
    if session is None:
        await websocket.close(code=4401)
        return
    await vm_screen_bridge.bridge_rfb_websocket(websocket, session)
