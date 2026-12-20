"""Release update notifications: latest unread per user, admin publishes."""

import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import ReleaseNotification, ReleaseNotificationRead, User
from app.routes.deps import get_current_user, require_admin
from app.schemas.common import Data
from app.schemas.release_notification import (
    ReleaseNotificationCreate,
    ReleaseNotificationOut,
    ReleaseNotificationReadOut,
)

router = APIRouter(prefix="/api/release-notifications", tags=["release-notifications"])


@router.get("/unread", response_model=Data[ReleaseNotificationOut | None])
def latest_unread(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Return only the newest unread update so new users are never flooded."""
    read_ids = select(ReleaseNotificationRead.notification_id).where(
        ReleaseNotificationRead.user_id == current_user.id
    )
    notification = db.scalar(
        select(ReleaseNotification)
        .where(ReleaseNotification.id.not_in(read_ids))
        .order_by(ReleaseNotification.published_at.desc(), ReleaseNotification.id.desc())
        .limit(1)
    )
    return {"data": notification}


@router.post("/{notification_id}/read", response_model=Data[ReleaseNotificationReadOut])
def mark_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Store this user's read receipt in the database."""
    notification = db.get(ReleaseNotification, notification_id)
    if notification is None:
        raise HTTPException(status_code=404, detail="Notif update tidak ditemukan")
    existing = db.scalar(
        select(ReleaseNotificationRead).where(
            ReleaseNotificationRead.notification_id == notification_id,
            ReleaseNotificationRead.user_id == current_user.id,
        )
    )
    if existing is None:
        db.add(
            ReleaseNotificationRead(
                notification_id=notification_id, user_id=current_user.id
            )
        )
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    return {"data": ReleaseNotificationReadOut(notification_id=notification_id)}


@router.post("", response_model=Data[ReleaseNotificationOut], status_code=status.HTTP_201_CREATED)
def publish(
    payload: ReleaseNotificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> dict:
    """Admin publishes one server or APK update announcement."""
    release_key = (payload.release_key or "").strip() or (
        "rilis-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        + "-" + secrets.token_hex(3)
    )
    notification = ReleaseNotification(
        release_key=release_key,
        kind=payload.kind,
        title=payload.title,
        body=payload.body,
        apk_url=payload.apk_url,
        apk_version=payload.apk_version,
        created_by_id=current_user.id,
    )
    db.add(notification)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Kode rilis sudah pernah diterbitkan"
        ) from exc
    db.refresh(notification)
    return {"data": notification}
