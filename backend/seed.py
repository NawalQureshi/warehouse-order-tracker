"""Creates demo users and 30 sample orders. Safe to run again."""
import asyncio
from app.seeding import run_seed

for line in asyncio.run(run_seed()):
    print(line)
