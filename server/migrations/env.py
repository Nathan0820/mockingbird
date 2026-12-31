from alembic import context
from sqlalchemy import create_engine

from app.models import Base, UtcDateTime
from app.store import database_url


def render_item(type_, obj, _autogen_context):
    # Keeps migrations independent of app code.
    return (
        "sa.DateTime()" if type_ == "type" and isinstance(obj, UtcDateTime) else False
    )


# Not store.open_database(): it enforces foreign keys, and SQLite changes a table by
# dropping and recreating it, which would then delete every row that points to it.
with create_engine(database_url()).connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_as_batch=True,
        render_item=render_item,
    )
    with context.begin_transaction():
        context.run_migrations()
