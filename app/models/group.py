from pydantic import BaseModel, Field
from typing import List
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId

class Member(BaseModel):
    user_id: PyObjectId = Field(...)
    role: str = Field(default="member") # "admin" or "member"

class Group(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    name: str
    created_by: PyObjectId = Field(...)
    members: List[Member] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}