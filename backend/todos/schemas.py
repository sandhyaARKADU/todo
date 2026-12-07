## Import datetime so response fields can use Python date and time values.
from datetime import datetime

## Import Pydantic tools to define and validate request and response data.
from pydantic import BaseModel, ConfigDict, Field, field_validator

## Define the validated data shape for a new task request.
class TodoCreate(BaseModel):

    ## Require a title containing between 1 and 255 characters.
    title: str = Field(..., min_length=1, max_length=255)

    ## Register a validator that runs after Pydantic parses the title as text.
    @field_validator("title")

    ## Tell Pydantic this validation method belongs to the schema class.
    @classmethod

    ## Trim extra spaces and reject a title that contains only whitespace.
    def validate_title(cls, value: str) -> str:

        ## Remove spaces at the start and end of the entered title.
        cleaned_title = value.strip()

        ## Reject a title if trimming left no characters.
        if not cleaned_title:

            ## Explain the validation problem so FastAPI can return it to the caller.
            raise ValueError("Title cannot be empty or whitespace-only.")

        ## Return the clean title that the service will store.
        return cleaned_title

## Define the validated data shape for replacing an existing task title.
class TodoUpdate(BaseModel):

    ## Require the replacement title to contain between 1 and 255 characters.
    title: str = Field(..., min_length=1, max_length=255)

    ## Register a validator that runs after Pydantic parses the title as text.
    @field_validator("title")

    ## Tell Pydantic this validation method belongs to the schema class.
    @classmethod

    ## Trim extra spaces and reject a title that contains only whitespace.
    def validate_title(cls, value: str) -> str:

        ## Remove spaces at the start and end of the replacement title.
        cleaned_title = value.strip()

        ## Reject a replacement title if trimming left no characters.
        if not cleaned_title:

            ## Explain the validation problem so FastAPI can return it to the caller.
            raise ValueError("Title cannot be empty or whitespace-only.")

        ## Return the clean title that the service will store.
        return cleaned_title

## Define the shape of task data that the API sends back to the frontend.
class TodoResponse(BaseModel):
    
    ## Allow Pydantic to read field values directly from SQLAlchemy model objects.
    model_config = ConfigDict(from_attributes=True)

    ## Return the unique database identifier as an integer.
    id: int

    ## Return the stored task title as text.
    title: str

    ## Return the task creation date and time.
    created_at: datetime

    ## Return the task's most recent update date and time.
    updated_at: datetime
