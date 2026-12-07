## Import hashing, constant-time comparison, random salt, and secure token tools.
import hashlib
import hmac
import secrets

## Import UTC date handling for session expiry.
from datetime import datetime, timedelta, timezone

## Import SQLAlchemy query construction.
from sqlalchemy import select
## Import database session typing.
from sqlalchemy.orm import Session

## Import the authentication database models.
from models.auth import AuthSession, User
## Import the registration request schema.
from auth.schemas import RegisterRequest

## Use a deliberately expensive password derivation with a random salt.
PASSWORD_ITERATIONS = 600_000
## Keep newly issued login sessions valid for seven days.
SESSION_LIFETIME = timedelta(days=7)


## Convert an aware UTC time to a naive UTC value for MySQL DATETIME columns.
def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


## Hash a password using PBKDF2-HMAC-SHA256 and a unique random salt.
def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt.hex()}${password_hash.hex()}"


## Verify a password without revealing whether individual hash bytes match.
def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, digest_text = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_text), int(iterations_text)
        ).hex()
        return hmac.compare_digest(candidate, digest_text)
    except (ValueError, TypeError):
        return False


## Create an opaque bearer token and store only its digest in the database.
def create_session(db: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    auth_session = AuthSession(
        user_id=user.id,
        token_hash=hashlib.sha256(token.encode("utf-8")).hexdigest(),
        expires_at=utc_now() + SESSION_LIFETIME,
    )
    db.add(auth_session)
    return token


## Register a user and issue the first login session in one transaction.
def register_user(db: Session, request: RegisterRequest) -> tuple[User, str] | None:
    existing_user = db.scalar(select(User).where(User.username == request.username))
    if existing_user is not None:
        return None

    user = User(username=request.username, password_hash=hash_password(request.password))
    db.add(user)
    try:
        db.flush()
        token = create_session(db, user)
        db.commit()
        db.refresh(user)
        return user, token
    except Exception:
        db.rollback()
        raise


## Verify login credentials and issue a new revocable session token.
def login_user(db: Session, username: str, password: str) -> tuple[User, str] | None:
    user = db.scalar(select(User).where(User.username == username))
    if user is None or not verify_password(password, user.password_hash):
        return None

    token = create_session(db, user)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    return user, token
