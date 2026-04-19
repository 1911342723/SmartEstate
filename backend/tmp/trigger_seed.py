import asyncio
import sys
import os

# Add the backend directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from infrastructure.database import get_db_session
from infrastructure.seed_data import seed_demo_data

async def main():
    print("开始初始化数据库结构...")
    from infrastructure.database import init_db
    await init_db()
    print("数据库结构初始化完毕，开始执行数据初始化...")
    async with get_db_session() as db:
        await seed_demo_data(db)
    print("数据初始化执行完毕")

if __name__ == "__main__":
    asyncio.run(main())
