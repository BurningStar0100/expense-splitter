from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from app.models.group import Group, Member
from app.schemas.group import GroupCreate, GroupInDB
from app.db.database import group_collection
from app.api.deps import get_current_user
from bson import ObjectId

router = APIRouter()

@router.post("/", response_model=GroupInDB)
async def create_group(group: GroupCreate, current_user: dict = Depends(get_current_user)):
    user_id = ObjectId(current_user["_id"])
    
    # The creator is automatically an admin
    members = [{"user_id": user_id, "role": "admin"}]
    for member_id_str in group.member_ids:
        members.append({"user_id": ObjectId(member_id_str), "role": "member"})

    new_group = {
        "name": group.name,
        "created_by": user_id,
        "members": members
    }
    
    result = await group_collection.insert_one(new_group)
    created_group = await group_collection.find_one({"_id": result.inserted_id})
    return created_group

# ... other group endpoints (GET, add-member, remove-member) with RBAC checks
# Example for add-member with RBAC
@router.post("/{group_id}/add-member")
async def add_member_to_group(group_id: str, member_data: Member, current_user: dict = Depends(get_current_user)):
    group = await group_collection.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    # RBAC Check: Is the current user an admin of this group?
    is_admin = any(
        m["user_id"] == ObjectId(current_user["_id"]) and m["role"] == "admin" 
        for m in group["members"]
    )
    if not is_admin:
        raise HTTPException(status_code=403, detail="Only group admins can add members")
        
    # Add the new member
    await group_collection.update_one(
        {"_id": ObjectId(group_id)},
        {"$push": {"members": {"user_id": ObjectId(member_data.user_id), "role": member_data.role}}}
    )
    return {"message": "Member added successfully"}