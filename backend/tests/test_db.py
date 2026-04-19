import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from modules.auth.domain.models import User

async def run():
    engine = create_async_engine("postgresql+asyncpg://postgres:postgres@localhost:5434/smart_estate")
    async with AsyncSession(engine) as session:
        res = await session.execute(select(User.username, User.phone, User.hashed_password))
        users = res.all()
        with open("tests/db_users.txt", "w", encoding="utf-8") as f:
            for u in users:
                f.write(f"User: {u.username} | Phone: {u.phone}\n")
                f.write(f"Hashed: {u.hashed_password}\n")
                f.write("-" * 40 + "\n")

asyncio.run(run())
