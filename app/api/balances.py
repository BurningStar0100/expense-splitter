from fastapi import APIRouter, Depends
from collections import defaultdict
from app.db.database import expense_collection, user_collection
from app.api.deps import get_current_user
from bson import ObjectId

router = APIRouter()

@router.get("/{group_id}/balances")
async def get_group_balances(group_id: str, current_user: dict = Depends(get_current_user)):
    balances = defaultdict(float)
    expenses = await expense_collection.find({"group_id": ObjectId(group_id)}).to_list(length=None)

    for expense in expenses:
        amount = expense["amount"]
        paid_by = expense["paid_by"]
        num_split = len(expense["split_between"])
        share = amount / num_split

        balances[str(paid_by)] += amount
        for member_id in expense["split_between"]:
            balances[str(member_id)] -= share
            
    # Fetch user names for better response
    user_ids = [ObjectId(uid) for uid in balances.keys()]
    users = await user_collection.find({"_id": {"$in": user_ids}}).to_list(length=None)
    user_map = {str(u["_id"]): u["name"] for u in users}

    named_balances = {user_map.get(uid): round(bal, 2) for uid, bal in balances.items()}
    return named_balances

@router.get("/{group_id}/settlements")
async def get_settlements(group_id: str, current_user: dict = Depends(get_current_user)):
    balances_response = await get_group_balances(group_id, current_user)
    
    # Invert map to get ID from name
    users = await user_collection.find({}).to_list(length=None)
    name_map = {u["name"]: str(u["_id"]) for u in users}

    balances = {name_map[name]: amount for name, amount in balances_response.items()}

    creditors = {user: amount for user, amount in balances.items() if amount > 0}
    debtors = {user: amount for user, amount in balances.items() if amount < 0}
    
    transactions = []
    
    while creditors and debtors:
        creditor_user, credit_amount = max(creditors.items(), key=lambda item: item[1])
        debtor_user, debt_amount = min(debtors.items(), key=lambda item: item[1])

        settle_amount = min(credit_amount, -debt_amount)

        transactions.append({
            "from": debtor_user, 
            "to": creditor_user,
            "amount": round(settle_amount, 2)
        })

        creditors[creditor_user] -= settle_amount
        debtors[debtor_user] += settle_amount

        if round(creditors[creditor_user], 2) == 0:
            del creditors[creditor_user]
        if round(debtors[debtor_user], 2) == 0:
            del debtors[debtor_user]
            
    # Fetch names for the final transaction list
    user_ids_in_transactions = {ObjectId(t["from"]) for t in transactions} | {ObjectId(t["to"]) for t in transactions}
    user_map = {str(u["_id"]): u["name"] for u in await user_collection.find({"_id": {"$in": list(user_ids_in_transactions)}}).to_list(length=None)}

    for t in transactions:
        t["from"] = user_map.get(t["from"])
        t["to"] = user_map.get(t["to"])

    return transactions