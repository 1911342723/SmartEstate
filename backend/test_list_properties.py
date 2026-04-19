import asyncio
import traceback
from infrastructure.database import get_db_session
from modules.property.use_cases.manage_property import list_properties

async def test():
    try:
        async with get_db_session() as db:
            result = await list_properties(db, page=1, size=20)
            print("OK_RES", result.model_dump())
    except Exception as e:
        print("EXACT_ERROR:", repr(e))
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
