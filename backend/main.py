## Import asynccontextmanager to define application startup work with lifespan.
from contextlib import asynccontextmanager

## Import AsyncIterator to describe the lifespan function's yield type.
from collections.abc import AsyncIterator

## Import FastAPI to create the backend application.
from fastapi import FastAPI, status

## Import CORS middleware so the browser frontend can call this backend.
from fastapi.middleware.cors import CORSMiddleware

## Import Base and engine for creating database tables during application startup.
from core.database import Base, engine

## Import all models so SQLAlchemy registers their tables before metadata is created.
from models import AuthSession, Todo, User

## Import the startup migration that adds ownership to an existing todos table.
from core.migrations import migrate_todo_user_id

## Import the grouped To-Do endpoints.
from todos.router import router as todos_router

## Import the grouped registration, login, logout, and current-user endpoints.
from auth.router import router as auth_router

## Define application startup work and allow FastAPI to serve requests after yield.
@asynccontextmanager
## Describe the startup and shutdown lifecycle used by the FastAPI application.
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    ## Create the todos table if it is missing from the existing todo_db database.
    Base.metadata.create_all(bind=engine)

    ## Add the task ownership column to an existing todos table when needed.
    migrate_todo_user_id()

    ## Signal that startup is complete and the application can receive requests.
    yield

## Create the FastAPI application and connect its startup lifecycle function.
app = FastAPI(lifespan=lifespan)

## Allow the frontend served from the local IP address to call this backend.
app.add_middleware(
    ## Select FastAPI's middleware for Cross-Origin Resource Sharing.
    CORSMiddleware,
    ## List the local browser origins that are allowed to call the API.
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500", "http://[::]:5500"],
    ## Allow the GET, POST, PUT, and DELETE methods used by this application.
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    ## Allow JSON Content-Type and bearer Authorization request headers.
    allow_headers=["Content-Type", "Authorization"],
)

## Connect account registration, login, logout, and current-user endpoints.
app.include_router(auth_router)

## Connect the To-Do router so its endpoints become part of this app.
app.include_router(todos_router)

## Register a simple endpoint for checking whether the backend is running.
@app.get("/", status_code=status.HTTP_200_OK)
## Define the function FastAPI runs for a GET request to the root URL.
def backend_status() -> dict[str, str]:
    ## Return a small JSON object that confirms the backend is available.
    return {"message": "To-Do backend is running"}
