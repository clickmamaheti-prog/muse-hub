"""Per-user workspace ownership guards.

Legacy rows are backfilled to the bootstrap admin during startup.  A row with
no owner is treated as admin-owned so an interrupted migration can never leak
legacy data to a member account.
"""

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models import Agent, Channel, Message, Task, User


def is_admin(user: User) -> bool:
    return user.role == "admin"


def owns(user: User, owner_id: int | None) -> bool:
    if owner_id is None:
        return is_admin(user)
    return owner_id == user.id


def owned_agent(db: Session, user: User, agent_id: int) -> Agent:
    agent = db.get(Agent, agent_id)
    if agent is None or not owns(user, agent.owner_id):
        raise NotFoundError("Agen tidak ditemukan")
    return agent


def owned_channel(db: Session, user: User, channel_id: int) -> Channel:
    channel = db.get(Channel, channel_id)
    if channel is None or not owns(user, channel.owner_id):
        raise NotFoundError("Kanal tidak ditemukan")
    return channel


def owned_task(db: Session, user: User, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if task is None or not owns(user, task.owner_id):
        raise NotFoundError("Tugas tidak ditemukan")
    return task


def owned_message(db: Session, user: User, message_id: int) -> Message:
    message = db.get(Message, message_id)
    if message is None:
        raise NotFoundError("Pesan tidak ditemukan")
    owned_channel(db, user, message.channel_id)
    return message


def owner_condition(db: Session, column, owner_id: int | None):
    """List filter: own rows, plus legacy ownerless rows for the admin only."""
    if owner_id is None:
        return column.is_not(None) | column.is_(None)
    user = db.get(User, owner_id)
    if user is not None and user.role == "admin":
        return or_(column == owner_id, column.is_(None))
    return column == owner_id
