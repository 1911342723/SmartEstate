"""Add is_approved column to users table."""
import asyncio
import sys
sys.path.insert(0, ".")

from sqlalchemy import text
from infrastructure.database import engine


async def migrate():
    async with engine.begin() as conn:
        # Check if column exists
        result = await conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name='users' AND column_name='is_approved'"
        ))
        if result.fetchone():
            print("Column is_approved already exists, skipping")
        else:
            await conn.execute(text(
                "ALTER TABLE users ADD COLUMN is_approved BOOLEAN DEFAULT TRUE"
            ))
            print("Column is_approved added")

        # Ensure all existing users have is_approved=TRUE
        await conn.execute(text(
            "UPDATE users SET is_approved = TRUE WHERE is_approved IS NULL"
        ))
        print("Migration complete")


asyncio.run(migrate())
