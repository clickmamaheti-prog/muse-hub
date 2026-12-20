"""Legacy database migration: owner columns added, old rows go to admin."""

from sqlalchemy import create_engine, text

from app.core.db import _migrate_owner_columns


def test_legacy_rows_backfill_to_admin(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path}/legacy.db")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE users (id INTEGER PRIMARY KEY, role TEXT)"))
        conn.execute(text("INSERT INTO users VALUES (7, 'admin'), (9, 'member')"))
        for table in ("agents", "channels", "tasks", "personal_memories", "scheduled_jobs"):
            conn.execute(text(f"CREATE TABLE {table} (id INTEGER PRIMARY KEY)"))
            conn.execute(text(f"INSERT INTO {table} VALUES (1), (2)"))
        conn.execute(text("CREATE TABLE playbooks (id INTEGER PRIMARY KEY, builtin INTEGER)"))
        conn.execute(text("INSERT INTO playbooks VALUES (1, 1), (2, 0)"))

    with engine.begin() as conn:
        _migrate_owner_columns(conn)
        # Idempotent: running again must not fail or reassign.
        _migrate_owner_columns(conn)

    with engine.connect() as conn:
        for table in ("agents", "channels", "tasks", "personal_memories", "scheduled_jobs"):
            owners = [row[0] for row in conn.execute(text(f"SELECT owner_id FROM {table} ORDER BY id"))]
            assert owners == [7, 7], table
        playbooks = [row[0] for row in conn.execute(text("SELECT owner_id FROM playbooks ORDER BY id"))]
        assert playbooks == [None, 7]
