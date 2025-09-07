import motor.motor_asyncio
from app.core.config import settings

client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGO_DETAILS)
db = client.expense_splitter

user_collection = db.get_collection("users")
group_collection = db.get_collection("groups")
expense_collection = db.get_collection("expenses")

async def create_indexes():
    """Create indexes for better query performance."""
    await user_collection.create_index("email", unique=True)
    await group_collection.create_index("members.user_id")
    await expense_collection.create_index("group_id")