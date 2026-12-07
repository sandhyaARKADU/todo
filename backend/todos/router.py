## Import FastAPI tools for routes, dependencies, errors, responses, and status codes.
from fastapi import APIRouter, Depends, HTTPException, Response, status

## Import Session to describe the database session each route receives.
from sqlalchemy.orm import Session

## Import the dependency that provides a database session for one request.
from core.database import get_db

## Import the dependency that validates the bearer token and returns its account.
from auth.dependencies import get_current_user

## Import the account model used to type the authenticated route parameter.
from models.auth import User

## Import schemas that validate request bodies and shape API responses.
from todos.schemas import TodoCreate, TodoResponse, TodoUpdate

## Import the service functions that perform database operations.
from todos.service import create_todo as create_todo_service
from todos.service import delete_todo as delete_todo_service
from todos.service import get_all_todos as get_all_todos_service
from todos.service import get_todo_by_id as get_todo_by_id_service
from todos.service import update_todo as update_todo_service

## Create a router that groups all task endpoints under the /todos prefix.
router = APIRouter(prefix="/todos", tags=["To-Dos"])

## Register the endpoint that creates a new task.
@router.post("/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
## Define the function FastAPI runs for a POST request to /todos/.
def create_todo_endpoint(
    ## Receive the JSON request body after TodoCreate validation.
    todo_data: TodoCreate,
    ## Ask FastAPI to provide a database session for this request.
    db: Session = Depends(get_db),
    ## Require a valid login and receive the account that owns the new task.
    current_user: User = Depends(get_current_user),
) -> TodoResponse:
    ## Call the service function and return the created database model.
    return create_todo_service(db, todo_data, current_user.id)

## Register the endpoint that retrieves all tasks.
@router.get("/", response_model=list[TodoResponse], status_code=status.HTTP_200_OK)
## Define the function FastAPI runs for a GET request to /todos/.
def read_all_todos_endpoint(
    ## Ask FastAPI to provide a database session for this request.
    db: Session = Depends(get_db),
    ## Require a valid login and receive the account whose tasks are requested.
    current_user: User = Depends(get_current_user),
) -> list[TodoResponse]:
    ## Call the service function and return the list of task models.
    return get_all_todos_service(db, current_user.id)

## Register the endpoint that retrieves one task using its id path parameter.
@router.get("/{todo_id}", response_model=TodoResponse, status_code=status.HTTP_200_OK)
## Define the function FastAPI runs for a GET request to /todos/{todo_id}.
def read_todo_endpoint(
    ## Receive the integer task id from the URL path.
    todo_id: int,
    ## Ask FastAPI to provide a database session for this request.
    db: Session = Depends(get_db),
    ## Require a valid login and receive the account that must own this task.
    current_user: User = Depends(get_current_user),
) -> TodoResponse:
    ## Ask the service to find the task with this id.
    todo = get_todo_by_id_service(db, todo_id, current_user.id)

    ## Check whether the service found a matching task.
    if todo is None:
        ## Tell the client that the requested task id does not exist.
        raise HTTPException(
            ## Use the standard not-found status code.
            status_code=status.HTTP_404_NOT_FOUND,
            ## Provide a readable error message in the response body.
            detail="To-Do not found",
        )

    ## Return the found task for response validation and JSON serialization.
    return todo

## Register the endpoint that replaces an existing task title.
@router.put("/{todo_id}", response_model=TodoResponse, status_code=status.HTTP_200_OK)
## Define the function FastAPI runs for a PUT request to /todos/{todo_id}.
def replace_todo_endpoint(
    ## Receive the integer task id from the URL path.
    todo_id: int,
    ## Receive and validate the replacement title from the JSON request body.
    todo_data: TodoUpdate,
    ## Ask FastAPI to provide a database session for this request.
    db: Session = Depends(get_db),
    ## Require a valid login and receive the account that must own this task.
    current_user: User = Depends(get_current_user),
) -> TodoResponse:
    ## Ask the service to replace the title of the selected task.
    todo = update_todo_service(db, todo_id, todo_data, current_user.id)

    ## Check whether the service found a matching task to update.
    if todo is None:
        ## Tell the client that the requested task id does not exist.
        raise HTTPException(
            ## Use the standard not-found status code.
            status_code=status.HTTP_404_NOT_FOUND,
            ## Provide a readable error message in the response body.
            detail="To-Do not found",
        )

    ## Return the updated task for response validation and JSON serialization.
    return todo

## Register the endpoint that deletes a task and returns no response body.
@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
## Define the function FastAPI runs for a DELETE request to /todos/{todo_id}.
def remove_todo_endpoint(
    ## Receive the integer task id from the URL path.
    todo_id: int,
    ## Ask FastAPI to provide a database session for this request.
    db: Session = Depends(get_db),
    ## Require a valid login and receive the account that must own this task.
    current_user: User = Depends(get_current_user),
) -> Response:
    ## Ask the service to delete the selected task and report whether it existed.
    was_deleted = delete_todo_service(db, todo_id, current_user.id)

    ## Check whether the service found a matching task to delete.
    if not was_deleted:
        ## Tell the client that the requested task id does not exist.
        raise HTTPException(
            ## Use the standard not-found status code.
            status_code=status.HTTP_404_NOT_FOUND,
            ## Provide a readable error message in the response body.
            detail="To-Do not found",
        )

    ## Return an empty response with the required 204 status code.
    return Response(status_code=status.HTTP_204_NO_CONTENT)
