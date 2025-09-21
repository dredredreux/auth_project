from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str

class ProfileBase(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class ProfileCreate(ProfileBase):
    user_id: int
    email: EmailStr

class ProfileOut(ProfileBase):
    user_id: int
    email: EmailStr