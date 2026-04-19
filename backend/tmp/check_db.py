
import asyncio
from sqlalchemy import text
from infrastructure.database import async_session_factory

async def check():
    async with async_session_factory() as session:
        print("Checking Users...")
        result = await session.execute(text("SELECT id, username, phone FROM users"))
        for row in result.all():
            print(f"User: id={row.id}, username={row.username}, phone={row.phone}")
            
        print("\nChecking Communities...")
        result = await session.execute(text("SELECT id, name FROM communities"))
        for row in result.all():
            print(f"Community: id={row.id}, name={row.name}")

        print("\nChecking Properties...")
        result = await session.execute(text("SELECT id, building, room_number FROM properties LIMIT 5"))
        for row in result.all():
            print(f"Property: id={row.id}, building={row.building}, room={row.room_number}")

        print("\nChecking Charge Items...")
        result = await session.execute(text("SELECT id, code FROM charge_items"))
        for row in result.all():
            print(f"ChargeItem: id={row.id}, code={row.code}")

if __name__ == "__main__":
    asyncio.run(check())
