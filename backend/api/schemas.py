from pydantic import BaseModel, Field

EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
USERNAME = r"^[A-Za-z0-9_]{3,20}$"


class RegisterIn(BaseModel):
    email: str = Field(pattern=EMAIL, max_length=254)
    username: str = Field(pattern=USERNAME)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(max_length=128)


class ForgotIn(BaseModel):
    email: str = Field(max_length=254)


class ResetIn(BaseModel):
    token: str = Field(max_length=200)
    password: str = Field(min_length=8, max_length=128)


class ChangePasswordIn(BaseModel):
    current_password: str = Field(max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UsernameIn(BaseModel):
    username: str = Field(pattern=USERNAME)


class TextIn(BaseModel):
    text: str = Field(min_length=2, max_length=200)
