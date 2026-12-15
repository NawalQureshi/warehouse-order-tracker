"""MongoDB access that is safe on serverless hosts (Vercel).

Serverless platforms can run each request on a different asyncio event loop, and an
AsyncMongoClient is tied to the loop it was created on. So the client is created lazily
and re-created whenever the running loop changes. The names `client`, `orders`, `users`
and `counters` still work exactly as before.
"""
import asyncio, os
from dotenv import load_dotenv
from pymongo import AsyncMongoClient

load_dotenv()
_state = {"client": None, "loop": None}

def get_client():
    loop = asyncio.get_running_loop()
    if _state["client"] is None or _state["loop"] is not loop:
        _state["client"] = AsyncMongoClient(
            os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
            serverSelectionTimeoutMS=5000, timeoutMS=8000, maxPoolSize=5)
        _state["loop"] = loop
    return _state["client"]

def get_db():
    return get_client()[os.getenv("DATABASE_NAME", "WarehouseDB")]

class _Client:
    def __getattr__(self, name):
        return getattr(get_client(), name)

class _Collection:
    def __init__(self, name):
        self._name = name
    def __getattr__(self, name):
        return getattr(get_db()[self._name], name)

client = _Client()
orders, users, counters = _Collection("orders"), _Collection("users"), _Collection("counters")
