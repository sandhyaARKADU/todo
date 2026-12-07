## Import datetime so the model fields can describe Python date and time values.
from datetime import datetime

## Import SQL column types and the database function used for current timestamps.
from sqlalchemy import DateTime, ForeignKey, Integer, String, func

## Import SQLAlchemy's typed model field helpers.
from sqlalchemy.orm import Mapped, mapped_column

## Import the shared base class that registers this model's table metadata.
from core.database import Base

## Define a Python ORM model that represents one row in the todos table.
class Todo(Base):
    ## Set the MySQL table name represented by this model.
    __tablename__ = "todos"

    ## Define the integer task identifier as the auto-increment primary key.
    id: Mapped[int] = mapped_column(
        ## Store the identifier as a MySQL integer.
        Integer,
        ## Make this column the unique primary key for each row.
        primary_key=True,
        ## Ask MySQL to generate the next identifier for new rows.
        autoincrement=True,
    )

    ## Define the required task title with a maximum length of 255 characters.
    title: Mapped[str] = mapped_column(
        ## Store the title as a MySQL VARCHAR with a 255-character limit.
        String(255),
        ## Prevent the database from storing a missing title value.
        nullable=False,
    )

    ## Store the owning user id; nullable preserves tasks created before accounts existed.
    user_id: Mapped[int | None] = mapped_column(
        ## Link this value to a registered account.
        ForeignKey("users.id", ondelete="CASCADE"),
        ## Index owner lookups used when listing and changing a user's tasks.
        index=True,
        ## Keep old rows unassigned until a user creates or owns new tasks.
        nullable=True,
    )

    ## Define the date and time MySQL records when the task is created.
    created_at: Mapped[datetime] = mapped_column(
        ## Store the creation time in a MySQL DATETIME column.
        DateTime,
        ## Ask MySQL to fill the creation time when a row is inserted.
        server_default=func.now(),
        ## Require every task row to have a creation time.
        nullable=False,
    )

    ## Define the date and time MySQL records when the task is last updated.
    updated_at: Mapped[datetime] = mapped_column(
        ## Store the update time in a MySQL DATETIME column.
        DateTime,
        ## Set the first update time when a row is inserted.
        server_default=func.now(),
        ## Set a new update time when SQLAlchemy updates this row.
        onupdate=func.now(),
        ## Require every task row to have an update time.
        nullable=False,
    )
