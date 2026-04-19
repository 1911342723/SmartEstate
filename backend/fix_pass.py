import asyncio
import bcrypt
from infrastructure.database import async_session_factory
from sqlalchemy import text

async def fix():
    # 1. Generate new hash
    salt = bcrypt.gensalt()
    pwd = b'123456'
    hashed = bcrypt.hashpw(pwd, salt).decode('utf-8')
    print("New hash:", hashed)
    
    # 2. Update DB
    async with async_session_factory() as session:
        await session.execute(
            text("UPDATE users SET hashed_password = :h WHERE username IN ('admin', 'manager', 'staff')"),
            {"h": hashed}
        )
        await session.commit()
    print("DB updated!")

asyncio.run(fix())
