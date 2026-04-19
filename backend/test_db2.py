import asyncio
import os
import sys
from sqlalchemy import text
from infrastructure.database import get_db_session

async def main():
    async with get_db_session() as db:
        res = await db.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'properties'"))
        cols = res.fetchall()
        print("Columns PROP:", [c[0] for c in cols])

if __name__ == "__main__":
    asyncio.run(main())
