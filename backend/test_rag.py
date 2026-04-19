"""直接测试 query_knowledge 流程"""
import asyncio
import sys
import os
import traceback

sys.path.insert(0, os.path.dirname(__file__))

async def test():
    from dotenv import load_dotenv
    load_dotenv()
    
    from infrastructure.database import async_session_factory
    from modules.property.schemas import RAGQueryRequest
    from modules.property.use_cases.manage_knowledge import query_knowledge
    
    async with async_session_factory() as db:
        try:
            request = RAGQueryRequest(query="物业费怎么交", top_k=3)
            result = await query_knowledge(db, request)
            print(f"查询成功!")
            print(f"回答: {result.answer}")
            print(f"来源数: {len(result.results)}")
        except Exception as e:
            print(f"查询失败: {e}")
            traceback.print_exc()

    from infrastructure.database import engine
    await engine.dispose()

asyncio.run(test())
