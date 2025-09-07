from pydantic import BaseModel, Field
from typing import List
from app.models.expense import Expense

class ExpenseCreate(BaseModel):
    description: str
    amount: float
    paid_by: str = Field(..., description="User ID of the person who paid.")
    split_between: List[str] = Field(..., description="List of user IDs who share the expense.")

class ExpenseInDB(Expense):
    pass