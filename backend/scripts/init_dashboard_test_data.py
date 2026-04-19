"""
初始化数据大盘测试数据。

运行方式：
cd backend
python -m scripts.init_dashboard_test_data
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, func

from app.core.settings import settings
from modules.property.domain.models import Property
from modules.work_order.domain.models import WorkOrder
from modules.financial.domain.models import FinancialLedger
from modules.qa_inspection.domain.models import InspectionTask
from modules.auth.domain.models import User
from shared.utils import generate_uuid, generate_order_number


async def init_test_data():
    """初始化测试数据"""
    
    # 创建数据库引擎
    engine = create_async_engine(settings.database_url, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        try:
            # 1. 创建测试用户
            print("创建测试用户...")
            user = User(
                id=generate_uuid(),
                username="test_admin",
                email="admin@test.com",
                hashed_password="$2b$12$test",  # 实际应用中需要正确的密码哈希
                role="admin",
            )
            session.add(user)
            await session.flush()
            
            # 2. 创建房产数据
            print("创建房产数据...")
            properties = []
            for i in range(20):
                prop = Property(
                    id=generate_uuid(),
                    building=f"A{i // 10 + 1}栋",
                    unit=f"{i % 10 + 1}单元",
                    room_number=f"{100 + i}",
                    area=85.5 + i * 2,
                    property_type="residential",
                    status="occupied",
                    created_at=datetime.utcnow() - timedelta(days=60 - i),
                )
                properties.append(prop)
                session.add(prop)
            await session.flush()
            
            # 3. 创建工单数据
            print("创建工单数据...")
            categories = ["水电维修", "设施维护", "清洁服务", "其他"]
            statuses = ["pending", "in_progress", "completed"]
            
            for i in range(50):
                days_ago = i % 30
                status = statuses[i % 3]
                
                order = WorkOrder(
                    id=generate_uuid(),
                    title=f"测试工单 {i + 1}",
                    description=f"这是第 {i + 1} 个测试工单",
                    fault_category=categories[i % len(categories)],
                    severity="moderate",
                    priority="medium",
                    reporter_id=user.id,
                    property_id=properties[i % len(properties)].id,
                    status=status,
                    created_at=datetime.utcnow() - timedelta(days=days_ago),
                    updated_at=datetime.utcnow() - timedelta(days=max(0, days_ago - 1)),
                )
                
                if status == "completed":
                    order.completed_at = datetime.utcnow() - timedelta(days=max(0, days_ago - 1))
                
                session.add(order)
            await session.flush()
            
            # 4. 创建财务数据（复式记账）
            print("创建财务数据...")
            
            # 获取当前最大序号
            max_seq_result = await db.execute(
                select(func.max(FinancialLedger.sequence))
            )
            current_seq = max_seq_result.scalar() or 0
            
            # 获取最新哈希值
            if current_seq > 0:
                last_entry_result = await db.execute(
                    select(FinancialLedger.hash_value)
                    .where(FinancialLedger.sequence == current_seq)
                )
                previous_hash = last_entry_result.scalar()
            else:
                previous_hash = "0" * 64  # 初始哈希
            
            income_categories = ['物业费', '租金', '停车费', '其他收入']
            expense_categories = ['维修费', '人工费', '水电费', '其他支出']
            
            for i in range(100):
                days_ago = i % 180
                is_income = i % 3 != 0
                amount = 1000 + (i * 100) % 5000
                current_seq += 1
                
                if is_income:
                    # 收入：借方为现金/银行，贷方为收入账户
                    debit_account = "现金" if i % 2 == 0 else "银行存款"
                    credit_account = "营业收入"
                    category = income_categories[i % len(income_categories)]
                else:
                    # 支出：借方为费用账户，贷方为现金/银行
                    debit_account = "管理费用"
                    credit_account = "现金" if i % 2 == 0 else "银行存款"
                    category = expense_categories[i % len(expense_categories)]
                
                # 计算哈希值（简化版）
                import hashlib
                hash_input = f"{previous_hash}{current_seq}{amount}{category}"
                current_hash = hashlib.sha256(hash_input.encode()).hexdigest()
                
                entry = FinancialLedger(
                    id=generate_uuid(),
                    entry_number=generate_order_number("FIN"),
                    sequence=current_seq,
                    transaction_date=datetime.utcnow() - timedelta(days=days_ago),
                    debit_account=debit_account,
                    credit_account=credit_account,
                    amount=amount,
                    building=properties[i % len(properties)].building if i % 3 == 0 else None,
                    description=f"测试流水 {i + 1}",
                    category=category,
                    previous_hash=previous_hash,
                    hash_value=current_hash,
                    operator_id=user.id,
                    created_at=datetime.utcnow() - timedelta(days=days_ago),
                )
                session.add(entry)
                previous_hash = current_hash
            
            await session.flush()
            
            # 5. 创建质检数据
            print("创建质检数据...")
            for i in range(30):
                days_ago = i % 60
                
                task = InspectionTask(
                    id=generate_uuid(),
                    task_type="routine",
                    title=f"质检任务 {i + 1}",
                    description=f"这是第 {i + 1} 个质检任务",
                    property_id=properties[i % len(properties)].id,
                    inspector_id=user.id,
                    status="completed" if i % 2 == 0 else "pending",
                    created_at=datetime.utcnow() - timedelta(days=days_ago),
                )
                session.add(task)
            
            await session.commit()
            print("✅ 测试数据初始化完成！")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ 初始化失败: {e}")
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_test_data())
