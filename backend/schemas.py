# FILE: backend/schemas.py

from pydantic import BaseModel

# Schema for creating a new admin
class AdminCreate(BaseModel):
    username: str
    email: str
    password: str

# Schema for displaying admin info (without the password)
class Admin(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True

# Schema for JWT token response
class Token(BaseModel):
    access_token: str
    token_type: str