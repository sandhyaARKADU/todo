## Import SQLAlchemy's select helper to build database read statements.
from sqlalchemy import select

## Import Session so every service function documents its database-session input.
from sqlalchemy.orm import Session

## Import the ORM model that represents rows in the todos table.
from models.todo import Todo

## Import schemas that contain already validated create and update data.
from todos.schemas import TodoCreate, TodoUpdate

## Create one task row from validated request data.
def create_todo(
    ## Receive the current request's database session.
    db: Session,
    ## Receive the validated task title from the request body.
    todo_data: TodoCreate,
    ## Receive the owning account id so tasks are private to that account.
    user_id: int,
) -> Todo:
    ## Create a Python ORM object that represents the new database row.
    new_todo = Todo(title=todo_data.title, user_id=user_id)

    ## Add the object to the session so SQLAlchemy tracks it for insertion.
    db.add(new_todo)

    ## Start handling the database write so failures can be rolled back.
    try:
        ## Commit the transaction so MySQL inserts the new task row.
        db.commit()

        ## Reload the inserted row so generated id and timestamps are available.
        db.refresh(new_todo)
    ## Catch a failed commit or refresh so the session can be returned to a clean state.
    except Exception:
        ## Undo any uncommitted changes from this failed database transaction.
        db.rollback()

        ## Pass the original error back to the caller for normal API error handling.
        raise

    ## Return the inserted ORM object to the router.
    return new_todo

## Retrieve every task row in ascending id order.
def get_all_todos(
    ## Receive the current request's database session.
    db: Session,
    ## Receive the owner id used to filter the task list.
    user_id: int,
) -> list[Todo]:
    ## Build a SELECT statement for this user's task rows in id order.
    statement = select(Todo).where(Todo.user_id == user_id).order_by(Todo.id)

    ## Execute the SELECT and collect all ORM objects into a Python list.
    todos = db.scalars(statement).all()

    ## Return the task list to the router.
    return todos

## Retrieve one task row by its database identifier.
def get_todo_by_id(
    ## Receive the current request's database session.
    db: Session,
    ## Receive the id from the API path parameter.
    todo_id: int,
    ## Receive the owner id so another user's task cannot be retrieved.
    user_id: int,
) -> Todo | None:
    ## Build a SELECT statement that filters by both id and owner.
    statement = select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)

    ## Execute the SELECT and return the matching object or None when absent.
    todo = db.scalar(statement)

    ## Return the found task or None so the router can decide whether to send 404.
    return todo

## Replace the title of one existing task row.
def update_todo(
    ## Receive the current request's database session.
    db: Session,
    ## Receive the id from the API path parameter.
    todo_id: int,
    ## Receive the validated replacement title from the request body.
    todo_data: TodoUpdate,
    ## Receive the owner id so another user's task cannot be changed.
    user_id: int,
) -> Todo | None:
    ## Look up the existing task before changing any database data.
    todo = get_todo_by_id(db, todo_id, user_id)

    ## Stop when no row has this id so the router can return a 404 response.
    if todo is None:
        ## Return None to signal that the requested task was not found.
        return None

    ## Change the title on the tracked ORM object so SQLAlchemy detects the update.
    todo.title = todo_data.title

    ## Start handling the database write so failures can be rolled back.
    try:
        ## Commit the transaction so MySQL updates the task row.
        db.commit()

        ## Reload the row so the latest database timestamp is available.
        db.refresh(todo)
    ## Catch a failed commit or refresh so the session can be returned to a clean state.
    except Exception:
        ## Undo any uncommitted changes from this failed database transaction.
        db.rollback()

        ## Pass the original error back to the caller for normal API error handling.
        raise

    ## Return the updated ORM object to the router.
    return todo

## Delete one existing task row by its database identifier.
def delete_todo(
    ## Receive the current request's database session.
    db: Session,
    ## Receive the id from the API path parameter.
    todo_id: int,
    ## Receive the owner id so another user's task cannot be removed.
    user_id: int,
) -> bool:
    ## Look up the existing task before asking SQLAlchemy to delete it.
    todo = get_todo_by_id(db, todo_id, user_id)

    ## Stop when no row has this id so the router can return a 404 response.
    if todo is None:
        ## Return False to signal that there was no task to delete.
        return False

    ## Start handling the database write so failures can be rolled back.
    try:
        ## Mark the tracked ORM object for deletion in this transaction.
        db.delete(todo)

        ## Commit the transaction so MySQL removes the task row.
        db.commit()
    ## Catch a failed delete or commit so the session can be returned to a clean state.
    except Exception:
        ## Undo any uncommitted changes from this failed database transaction.
        db.rollback()

        ## Pass the original error back to the caller for normal API error handling.
        raise

    ## Return True to signal that the task was found and deleted.
    return True
