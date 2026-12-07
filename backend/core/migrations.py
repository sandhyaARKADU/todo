## Import SQLAlchemy schema inspection and raw SQL support.
from sqlalchemy import inspect, text

## Import the database engine used by application startup.
from core.database import engine


## Add user ownership to an existing todos table without discarding saved rows.
def migrate_todo_user_id() -> None:
    inspector = inspect(engine)
    columns = {column["name"] for column in inspector.get_columns("todos")}
    foreign_keys = inspector.get_foreign_keys("todos")
    indexes = {index["name"] for index in inspector.get_indexes("todos")}

    with engine.begin() as connection:
        if "user_id" not in columns:
            connection.execute(text("ALTER TABLE todos ADD COLUMN user_id INTEGER NULL"))
        if "ix_todos_user_id" not in indexes:
            connection.execute(text("CREATE INDEX ix_todos_user_id ON todos (user_id)"))
        if not any(key.get("constrained_columns") == ["user_id"] for key in foreign_keys):
            connection.execute(
                text(
                    "ALTER TABLE todos ADD CONSTRAINT fk_todos_user_id_users "
                    "FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE"
                )
            )
