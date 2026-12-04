
from sqlalchemy import inspect, text
from database.database import engine

inspector = inspect(engine)

columns = [
    column["name"]
    for column in inspector.get_columns("users")
]

if "active_session_id" not in columns:
    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE users "
                "ADD COLUMN active_session_id INTEGER"
            )
        )

    print("Migration successful: active_session_id added.")
else:
    print("Migration already applied. No changes needed.")
