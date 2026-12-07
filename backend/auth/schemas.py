## Import regular expressions and Pydantic tools for validating account data.
import re
from pydantic import BaseModel, Field, field_validator

## Define the data required to register an account.
class RegisterRequest(BaseModel):
    ## Require a username between 3 and 50 characters.
    username: str = Field(min_length=3, max_length=50)

    ## Require a password between 8 and 128 characters.
    password: str = Field(min_length=8, max_length=128)

    ## Normalize and validate the username before service code receives it.
    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        ## Remove surrounding whitespace and make usernames case-insensitive.
        username = value.strip().lower()
        ## Enforce the length rule again after trimming surrounding whitespace.
        if not 3 <= len(username) <= 50:
            raise ValueError("Username must contain between 3 and 50 characters.")
        ## Permit email-style usernames and common username punctuation, but no spaces.
        if (
            not re.fullmatch(r"[a-z0-9._@+-]+", username)
            or username.startswith((".", "@"))
            or username.endswith((".", "@"))
            or username.count("@") > 1
        ):
            raise ValueError("Enter a username or email address without spaces.")
        ## Return the normalized username for uniqueness checks and storage.
        return username


## Define the credentials required to log in.
class LoginRequest(BaseModel):
    ## Accept the account username.
    username: str = Field(min_length=3, max_length=50)
    ## Accept the account password without transforming it.
    password: str = Field(min_length=1, max_length=128)

    ## Normalize username casing so login matches registration behavior.
    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        return value.strip().lower()


## Define safe account details returned to the browser.
class UserResponse(BaseModel):
    ## Return the database identifier.
    id: int
    ## Return the normalized username.
    username: str


## Define the login and registration token response.
class AuthResponse(BaseModel):
    ## Return the bearer token once so the frontend can use it for this session.
    access_token: str
    ## Tell clients to send the token as an HTTP Bearer credential.
    token_type: str = "bearer"
    ## Return safe user details alongside the token.
    user: UserResponse
