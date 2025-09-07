from fastapi import FastAPI
from app.api import auth, groups, expenses, balances
from app.db.database import create_indexes

app = FastAPI(title="Expense Splitter API")

@app.on_event("startup")
async def startup_db_client():
    # This is where you can create indexes
    await create_indexes()

app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(groups.router, prefix="/groups", tags=["Groups"])
app.include_router(expenses.router, prefix="/groups/{group_id}/expenses", tags=["Expenses"])
app.include_router(balances.router, prefix="/balances", tags=["Balances & Settlements"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the Expense Splitter API"}