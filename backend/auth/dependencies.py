## Import the dataclass helper for a small authenticated request context.
from dataclasses import dataclass
## Import SHA-256 for looking up the stored token digest.
import hashlib

## Import datetime for checking session expiration.
from datetime import datetime

## Import FastAPI authentication and dependency tools.
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
## Import SQLAlchemy query construction and session type.
from sqlalchemy import select
from sqlalchemy.orm import Session

## Import the request-scoped database dependency.
from core.database import get_db
## Import the account and session models.
from models.auth import AuthSession, User
## Import the shared UTC clock helper.
from auth.service import utc_now

## Parse Bearer credentials while allowing our dependency to return a consistent 401.
bearer_scheme = HTTPBearer(auto_error=False)


## Keep the authenticated user and exact session together for routes such as logout.
@dataclass
class AuthContext:
    user: User
    auth_session: AuthSession


## Validate the Bearer token, its active session, and its associated account.
def get_auth_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> AuthContext:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_hash = hashlib.sha256(credentials.credentials.encode("utf-8")).hexdigest()
    auth_session = db.scalar(
        select(AuthSession).where(AuthSession.token_hash == token_hash)
    )
    if auth_session is None or auth_session.revoked_at is not None or auth_session.expires_at <= utc_now():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session is invalid or expired",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.get(User, auth_session.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is unavailable",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return AuthContext(user=user, auth_session=auth_session)


## Provide the authenticated account to protected To-Do routes.
def get_current_user(context: AuthContext = Depends(get_auth_context)) -> User:
    return context.user
