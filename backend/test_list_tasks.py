import asyncio
import os
import sys

from infrastructure.database import get_db_session
from modules.qa_inspection.use_cases.manage_inspection import list_tasks

async def main():
    try:
        async with get_db_session() as db:
            tasks = await list_tasks(db)
            print("Success:", len(tasks))
    except Exception as e:
        print("EXACT_ERROR:", repr(e))

if __name__ == "__main__":
    asyncio.run(main())
