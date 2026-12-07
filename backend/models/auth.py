## Import datetime for session creation and expiration timestamps.
from datetime import datetime

## Import SQL column types and a foreign-key helper.
from sqlalchemy import DateTime, ForeignKey, Integer, String, func

## Import SQLAlchemy's typed model helpers.
from sqlalchemy.orm import Mapped, mapped_column

## Import the shared base class used by every database model.
from core.database import Base

## Represent one registered application account.
class User(Base):
    ## Store accounts in the users table.
    __tablename__ = "users"

    ## Assign each account a database-generated identifier.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    ## Store a unique normalized username.
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)

    ## Store only the password hash, never the original password.
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    ## Record when the account was created.
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


## Represent one revocable login session.
class AuthSession(Base):
    ## Store sessions separately so logout can revoke a token.
    __tablename__ = "auth_sessions"

    ## Assign each session a database-generated identifier.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    ## Link the session to the account that logged in.
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    ## Store a SHA-256 digest instead of the bearer token itself.
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)

    ## Record when the session expires.
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    ## Record when the session was revoked; NULL means it is not revoked.
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    ## Record when the session was created.
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
