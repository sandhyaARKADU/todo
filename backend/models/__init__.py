## Import authentication models so SQLAlchemy registers their tables in metadata.
from models.auth import AuthSession, User

## Import the To-Do model so SQLAlchemy registers its table in metadata.
from models.todo import Todo

## List the models this package makes available to application startup.
__all__ = ["AuthSession", "Todo", "User"]
