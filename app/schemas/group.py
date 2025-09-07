from pydantic import BaseModel, Field
from typing import List, Optional
from app.models.group import Group

class GroupCreate(BaseModel):
    name: str
    member_ids: List[str] = Field(..., description="List of user IDs to be added as members.")

class MemberCreate(BaseModel):
    user_id: str
    role: str = "member"

class GroupInDB(Group):
    pass