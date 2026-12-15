import os, random
from datetime import datetime, timedelta, timezone
from . import database as db
from .security import hash_pw

PRODUCTS = ["Pallet Jack", "Safety Helmets", "Packing Tape", "LED Panels", "Office Chairs", "Laptop Stands", "Cable Reels"]
NAMES = ["Ayesha Khan", "Bilal Ahmed", "Sara Malik", "Usman Tariq", "Hina Raza", "Omar Farooq", "Zainab Ali"]
CITIES = ["Islamabad", "Lahore", "Karachi", "Peshawar", "Multan"]
FLOW = {"Packing": ["Packing"], "Dispatched": ["Packing", "Dispatched"],
        "Delivered": ["Packing", "Dispatched", "Delivered"], "Exception": ["Packing", "Exception"]}

async def run_seed():
    """Creates indexes, demo users and 30 sample orders. Safe to run again."""
    log = []
    await db.orders.create_index("orderId", unique=True)
    await db.orders.create_index("status")
    await db.users.create_index("username", unique=True)
    for name in ("admin", "staff", "viewer"):
        pw = os.getenv(name.upper() + "_PASSWORD", name + "123")
        await db.users.update_one({"username": name}, {"$set": {"role": name, "password": hash_pw(pw)}}, upsert=True)
    log.append("Users ready: admin, staff, viewer")
    if await db.orders.count_documents({}):
        log.append("Orders already exist; skipping samples")
        return log
    random.seed(1)
    for i in range(1, 31):
        final = random.choice(list(FLOW))
        start = datetime.now(timezone.utc) - timedelta(days=random.randint(1, 20))
        history = [{"status": s, "by": "staff", "at": (start + timedelta(hours=6 * k)).isoformat(timespec="seconds"),
                    "note": "Order created" if k == 0 else ("Address could not be verified" if s == "Exception" else "")}
                   for k, s in enumerate(FLOW[final])]
        await db.orders.insert_one({"orderId": 1000 + i, "customerName": random.choice(NAMES), "product": random.choice(PRODUCTS),
                                    "quantity": random.randint(1, 50), "address": random.choice(CITIES) + ", Pakistan",
                                    "status": final, "createdAt": history[0]["at"], "updatedAt": history[-1]["at"],
                                    "createdBy": "staff", "history": history})
    await db.counters.update_one({"_id": "orders"}, {"$set": {"seq": 30}}, upsert=True)
    log.append("30 sample orders added")
    return log
