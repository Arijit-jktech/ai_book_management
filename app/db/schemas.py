from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum
# -------------------
# User Schemas
# -------------------

class RoleEnum(str, Enum):
    user = "user"
    admin = "admin"


class UserCreateWithRole(BaseModel):
    username: str = Field(...)
    password: str = Field(...)
    role: RoleEnum = Field(default=RoleEnum.user)

class UserLogin(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)


class UserRead(BaseModel):
    id: int
    username: str
    role: str

    class Config:
        from_attributes = True


# -------------------
# Book Schemas
# -------------------

class BookBase(BaseModel):
    title: str
    author: str
    genre: Optional[str] = None
    year_published: Optional[int] = None


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    genre: Optional[str] = None
    year_published: Optional[int] = None
    summary: Optional[str] = None


class BookRead(BookBase):
    id: int
    summary: Optional[str] = None

    class Config:
        from_attributes = True


# -------------------
# Review Schemas
# -------------------

class ReviewCreate(BaseModel):
    review_text: str
    rating: int = Field(..., ge=1, le=5)


class ReviewRead(BaseModel):
    id: int
    review_text: str
    rating: int
    user_id: int

    class Config:
        from_attributes = True


# -------------------
# Aggregated Response Schemas
# -------------------

class BookWithReviews(BookRead):
    reviews: List[ReviewRead] = []
