"""Startup bootstrap: default admin account and #general channel."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models.base import utcnow
from app.models import Agent, AgentRun, Channel, ReleaseNotification, User


def ensure_default_admin(db: Session) -> None:
    """Create the configured admin account when it does not exist yet."""
    existing = db.scalar(select(User.id).where(User.username == settings.admin_username))
    if existing is not None:
        return
    db.add(
        User(
            username=settings.admin_username,
            password_hash=hash_password(settings.admin_password),
            role="admin",
        )
    )
    db.commit()


def ensure_general_channel(db: Session) -> None:
    """Create the admin #general channel and backfill legacy ownership."""
    admin = db.scalar(select(User).where(User.role == "admin").order_by(User.id.asc()))
    if admin is not None:
        from sqlalchemy import text as _text
        for table in ("agents", "channels", "tasks", "personal_memories", "scheduled_jobs"):
            db.execute(_text(f"UPDATE {table} SET owner_id = :aid WHERE owner_id IS NULL"), {"aid": admin.id})
        db.execute(_text("UPDATE playbooks SET owner_id = :aid WHERE owner_id IS NULL AND builtin = 0"), {"aid": admin.id})
        db.commit()
    existing = db.scalar(select(Channel.id).where(Channel.slug == "general"))
    if existing is not None:
        return
    db.add(Channel(slug="general", name="#general", topic="Kanal utama",
                   owner_id=admin.id if admin is not None else None))
    db.commit()

FIRST_RELEASE_KEY = "2026-12-21-login-workspace-bahasa-indonesia"


def ensure_first_release_notification(db: Session) -> None:
    """Seed the first update notice once, idempotent by release key."""
    existing = db.scalar(
        select(ReleaseNotification.id).where(
            ReleaseNotification.release_key == FIRST_RELEASE_KEY
        )
    )
    if existing is not None:
        return
    db.add(
        ReleaseNotification(
            release_key=FIRST_RELEASE_KEY,
            kind="server",
            title="Muse Hub sudah diperbarui",
            body=(
                "Login baru dengan logo kucing, daftar akun sendiri, "
                "workspace pribadi untuk tiap user, dan Bahasa Indonesia. "
                "Menu baru dari server langsung tampil di aplikasi ini, "
                "tidak perlu update APK."
            ),
        )
    )
    db.commit()


def recover_orphaned_runs(db: Session) -> int:
    """Fail runs left running by a restart and release their busy agents."""
    runs = list(db.scalars(select(AgentRun).where(AgentRun.status == "running")).all())
    for run in runs:
        run.status = "failed"
        run.finished_at = utcnow()
        run.error_detail = "server_restarted"
    agents = list(db.scalars(select(Agent).where(Agent.status.in_(("working", "thinking")))).all())
    for agent in agents:
        agent.status = "idle"
        agent.current_task_id = None
        agent.current_step = "服务重启后已恢复"
    db.commit()
    return len(runs)


def bootstrap_defaults(db: Session) -> None:
    """Idempotently seed data required for a usable installation."""
    ensure_default_admin(db)
    ensure_general_channel(db)
    ensure_first_release_notification(db)
