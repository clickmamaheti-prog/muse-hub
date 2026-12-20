"""Release update notifications shown once per user."""

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, IdMixin, utcnow


class ReleaseNotification(IdMixin, CreatedAtMixin, Base):
    """One published server or APK update announcement."""

    __tablename__ = "release_notifications"
    __table_args__ = (
        CheckConstraint("kind IN ('server', 'apk')", name="ck_release_notifications_kind"),
    )

    release_key: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(16), default="server", nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    apk_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    apk_version: Mapped[str | None] = mapped_column(String(40), nullable=True)
    created_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True, nullable=False
    )


class ReleaseNotificationRead(IdMixin, CreatedAtMixin, Base):
    """Per-user read receipt, stored in the database across devices."""

    __tablename__ = "release_notification_reads"
    __table_args__ = (
        UniqueConstraint("notification_id", "user_id", name="uq_release_notification_read_user"),
    )

    notification_id: Mapped[int] = mapped_column(
        ForeignKey("release_notifications.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    read_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
