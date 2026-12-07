## Import FastAPI route, dependency, error, response, and status tools.
from fastapi import APIRouter, Depends, HTTPException, Response, status
## Import database session typing.
from sqlalchemy.orm import Session
## Import the database uniqueness error used for concurrent registrations.
from sqlalchemy.exc import IntegrityError

## Import the request-scoped database dependency.
from core.database import get_db
## Import authenticated context validation for the current session.
from auth.dependencies import AuthContext, get_auth_context
## Import authentication request and response schemas.
from auth.schemas import AuthResponse, LoginRequest, RegisterRequest, UserResponse
## Import account creation and login services.
from auth.service import login_user, register_user, utc_now

## Group account endpoints under /auth.
router = APIRouter(prefix="/auth", tags=["Authentication"])


## Register a new account and return its first bearer session.
@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_endpoint(request: RegisterRequest, db: Session = Depends(get_db)) -> AuthResponse:
    try:
        result = register_user(db, request)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username is already registered")
    if result is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username is already registered")
    user, token = result
    return AuthResponse(access_token=token, user=UserResponse(id=user.id, username=user.username))


## Verify credentials and return a new bearer session.
@router.post("/login", response_model=AuthResponse, status_code=status.HTTP_200_OK)
def login_endpoint(request: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    result = login_user(db, request.username, request.password)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user, token = result
    return AuthResponse(access_token=token, user=UserResponse(id=user.id, username=user.username))


## Revoke the current session so its bearer token can no longer be used.
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_endpoint(
    context: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> Response:
    context.auth_session.revoked_at = utc_now()
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


## Return the account associated with the current valid bearer token.
@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
def current_user_endpoint(context: AuthContext = Depends(get_auth_context)) -> UserResponse:
    return UserResponse(id=context.user.id, username=context.user.username)
