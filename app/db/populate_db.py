import asyncio
import os
from dotenv import load_dotenv
import motor.motor_asyncio
from bson import ObjectId
from passlib.context import CryptContext
import random
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

# --- Configuration ---
MONGO_DETAILS = os.getenv("MONGO_DETAILS")
if not MONGO_DETAILS:
    raise ValueError("MONGO_DETAILS environment variable not set!")

# Use the same password hashing context as the main application
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

# --- Dummy Data Definitions ---

# 1. Users
USERS_DATA = [
    {"name": "Alice", "email": "alice@example.com", "password": "password123"},
    {"name": "Bob", "email": "bob@example.com", "password": "password123"},
    {"name": "Charlie", "email": "charlie@example.com", "password": "password123"},
    {"name": "Diana", "email": "diana@example.com", "password": "password123"},
    {"name": "Eve", "email": "eve@example.com", "password": "password123"},
]

# 2. Groups
GROUPS_DATA = [
    {
        "name": "Goa Trip",
        "creator_email": "alice@example.com",
        "member_emails": ["bob@example.com", "charlie@example.com"]
    },
    {
        "name": "Apartment Rent",
        "creator_email": "diana@example.com",
        "member_emails": ["alice@example.com", "bob@example.com"]
    },
    {
        "name": "Project Lunch",
        "creator_email": "charlie@example.com",
        "member_emails": ["diana@example.com", "eve@example.com", "alice@example.com"]
    }
]

# 3. Expenses (will be generated dynamically)
EXPENSE_DESCRIPTIONS = {
    "Goa Trip": ["Flight Tickets", "Hotel Stay", "Dinner at Britto's", "Scooter Rental"],
    "Apartment Rent": ["Monthly Rent - August", "Electricity Bill", "Internet Bill", "Groceries"],
    "Project Lunch": ["Team Lunch at BBQ", "Coffee and Snacks", "Pizza Party"]
}


async def populate_data():
    """Connects to DB, clears old data, and inserts new dummy data."""
    print("Starting database population script...")

    # --- Database Connection ---
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_DETAILS)
    db = client.expense_splitter
    print(f"Connected to MongoDB: {db.name}")

    # --- 1. Clear Existing Data ---
    print("Clearing existing collections...")
    await db.users.delete_many({})
    await db.groups.delete_many({})
    await db.expenses.delete_many({})
    print("Collections cleared.")

    # --- 2. Create Users ---
    print("Creating users...")
    users_to_insert = []
    for user in USERS_DATA:
        user["hashed_password"] = get_password_hash(user["password"])
        del user["password"]  # Remove plain password
        user["created_at"] = datetime.utcnow()
        users_to_insert.append(user)
    
    await db.users.insert_many(users_to_insert)
    print(f"{len(users_to_insert)} users created.")

    # Fetch created users to get their ObjectIds
    users_cursor = db.users.find({})
    users_from_db = await users_cursor.to_list(length=None)
    user_map = {user["email"]: user for user in users_from_db}

    # --- 3. Create Groups ---
    print("Creating groups...")
    groups_to_insert = []
    for group_data in GROUPS_DATA:
        creator = user_map[group_data["creator_email"]]
        
        # Creator is always an admin
        members = [{"user_id": creator["_id"], "role": "admin"}]
        
        # Add other members
        for email in group_data["member_emails"]:
            if email in user_map:
                members.append({"user_id": user_map[email]["_id"], "role": "member"})
        
        new_group = {
            "name": group_data["name"],
            "created_by": creator["_id"],
            "members": members,
            "created_at": datetime.utcnow()
        }
        groups_to_insert.append(new_group)

    await db.groups.insert_many(groups_to_insert)
    print(f"{len(groups_to_insert)} groups created.")

    # Fetch created groups to get their ObjectIds
    groups_cursor = db.groups.find({})
    groups_from_db = await groups_cursor.to_list(length=None)

    # --- 4. Create Expenses ---
    print("Creating expenses...")
    expenses_to_insert = []
    for group in groups_from_db:
        group_name = group["name"]
        member_ids = [member["user_id"] for member in group["members"]]
        
        if group_name in EXPENSE_DESCRIPTIONS:
            for desc in EXPENSE_DESCRIPTIONS[group_name]:
                paid_by_user_id = random.choice(member_ids)
                
                # Split between a random subset of members (at least 1)
                num_to_split = random.randint(1, len(member_ids))
                split_between_ids = random.sample(member_ids, k=num_to_split)

                new_expense = {
                    "group_id": group["_id"],
                    "description": desc,
                    "amount": round(random.uniform(500, 5000), 2),
                    "paid_by": paid_by_user_id,
                    "split_between": split_between_ids,
                    "created_at": datetime.utcnow()
                }
                expenses_to_insert.append(new_expense)

    if expenses_to_insert:
        await db.expenses.insert_many(expenses_to_insert)
        print(f"{len(expenses_to_insert)} expenses created.")

    # --- Cleanup ---
    client.close()
    print("Database population complete. Connection closed.")


if __name__ == "__main__":
    asyncio.run(populate_data())