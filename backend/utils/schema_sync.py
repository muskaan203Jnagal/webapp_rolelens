"""
Lightweight schema-sync for SQLite during development.

This project doesn't use Alembic migrations (out of scope for the project's
size), which means adding a new column to a SQLAlchemy model does NOT
automatically add it to an existing .db file on disk - SQLite just keeps
the old schema, and every query touching the new column then fails with
"no such column: <table>.<column>".

sync_schema() closes that gap: on every app startup, it compares each
model's declared columns against what actually exists in the database and
adds any missing ones with ALTER TABLE ... ADD COLUMN. This is safe to run
every time the app starts (it's a no-op once the schema is caught up) and
means a stale local .db file self-heals instead of crashing every request
that touches the new column.

Limitations (fine for this project's scope, worth knowing):
- Only ADDS missing columns; it never renames, drops, or changes a column's
  type. If a column's type needs to change, the .db file still needs to be
  recreated by hand.
- New columns are added as nullable with no server-side default beyond what
  is specified below, so existing rows get NULL/empty values for them.
"""
import logging
from sqlalchemy import inspect, text

log = logging.getLogger("rolelens.schema")

# SQLite column type + default to use for anything ADD COLUMN needs to create.
# Extend this if a future model field isn't covered by the fallback below.
_TYPE_OVERRIDES = {
    # column_name: (sql_type, default_sql)
    "career_path": ("TEXT", "'[]'"),
    "learning_resources": ("TEXT", "'[]'"),
}


def sync_schema(db):
    """Call this once, right after db.create_all(), inside the app context."""
    inspector = inspect(db.engine)
    existing_tables = set(inspector.get_table_names())

    for table in db.metadata.sorted_tables:
        if table.name not in existing_tables:
            continue  # brand-new table - db.create_all() already handled it

        existing_columns = {col["name"] for col in inspector.get_columns(table.name)}

        for column in table.columns:
            if column.name in existing_columns:
                continue

            sql_type, default_sql = _TYPE_OVERRIDES.get(column.name, ("TEXT", "NULL"))
            ddl = f"ALTER TABLE {table.name} ADD COLUMN {column.name} {sql_type} DEFAULT {default_sql}"
            try:
                with db.engine.connect() as conn:
                    conn.execute(text(ddl))
                    conn.commit()
                log.warning("Schema sync: added missing column %s.%s", table.name, column.name)
            except Exception as e:
                log.error("Schema sync failed for %s.%s: %s", table.name, column.name, e)
