## Import create_engine so SQLAlchemy can manage database connections.
from sqlalchemy import create_engine

## Import DeclarativeBase to define a shared parent for database models.
## Import sessionmaker to create database sessions for requests.
from sqlalchemy.orm import DeclarativeBase, sessionmaker

## Import the database URL assembled from environment variables.
from core.config import DATABASE_URL

## Create the SQLAlchemy engine that will open connections when needed.
engine = create_engine(DATABASE_URL, echo=False)

## Create a factory that makes a new database session for each caller.
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

## Define the shared base class used by SQLAlchemy database models.
class Base(DeclarativeBase):
    ## Use pass because the base class needs no extra behavior yet.
    pass

## Define the FastAPI dependency that provides a session to one request.
def get_db():
    ## Create a fresh database session for the current request.
    db = SessionLocal()

    ## Begin cleanup handling so the session closes even when an error occurs.
    try:
        ## Yield the session so FastAPI can inject it into a route.
        yield db
    ## Always close the session after the request has finished.


    finally:
        ## Release this session's connection resources back to the engine.
        
        db.close()
