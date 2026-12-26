
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5)
    category: str
    priority: str = "Medium"
