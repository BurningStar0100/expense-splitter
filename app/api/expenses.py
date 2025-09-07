from fastapi import APIRouter, Depends, Query
from typing import List
from app.schemas.expense import ExpenseCreate, ExpenseInDB
from app.db.database import expense_collection
from app.api.deps import get_current_user
from bson import ObjectId
import math

router = APIRouter()

@router.post("/", response_model=ExpenseInDB)
async def add_expense(group_id: str, expense: ExpenseCreate, current_user: dict = Depends(get_current_user)):
    # ... logic to add expense ...
    pass

@router.get("/")
async def list_expenses(
    group_id: str, 
    page: int = 1, 
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    skip = (page - 1) * limit
    total_expenses = await expense_collection.count_documents({"group_id": ObjectId(group_id)})
    
    expenses_cursor = expense_collection.find({"group_id": ObjectId(group_id)}).skip(skip).limit(limit)
    expenses = await expenses_cursor.to_list(length=limit)

    return {
        "page": page,
        "limit": limit,
        "total_expenses": total_expenses,
        "total_pages": math.ceil(total_expenses / limit),
        "expenses": expenses,
    }