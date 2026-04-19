"""
示例数据初始化脚本。
全面覆盖管理端各模块大批量测试数据。
"""

import logging
import asyncio
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import Base
from modules.property.domain.models import PropertyKnowledge
from modules.property.use_cases.manage_knowledge import create_knowledge
from modules.property.schemas import KnowledgeCreate

logger = logging.getLogger(__name__)

# 使用 \\: 转移 URL 中的冒号，解决 SQLAlchemy text() 绑定参数误判问题
FULL_SEED_SQL = """
DO $$
BEGIN
    -- 1. 小区
    IF NOT EXISTS (SELECT 1 FROM communities WHERE id = 'comm-001') THEN
        INSERT INTO communities (id, name, address, contact_phone, contact_person, total_buildings, total_units, total_area, description, is_active, created_at, updated_at) VALUES
          ('comm-001', '阳光花园', '北京市朝阳区阳光大道100号', '010-12345678', '张经理', 12, 960, 85000.0, '高端住宅小区，配套完善', true, NOW(), NOW()),
          ('comm-002', '翠湖湾', '北京市海淀区翠湖路200号', '010-87654321', '李主管', 8, 640, 52000.0, '花园式社区，绿化率40%%', true, NOW(), NOW());
    END IF;

    -- 2. 收费项目
    IF NOT EXISTS (SELECT 1 FROM charge_items WHERE id = 'ci-001') THEN
        INSERT INTO charge_items (id, community_id, name, code, category, description, is_active, created_at, updated_at) VALUES
          ('ci-001', 'comm-001', '物业管理费', 'PROP_FEE_001', 'property_fee', '按建筑面积收取的物业管理服务费', true, NOW(), NOW()),
          ('ci-002', 'comm-001', '公摊水费', 'WATER_SHARE_001', 'utility', '公共区域用水费用分摊', true, NOW(), NOW());
        
        INSERT INTO charging_rules (id, charge_item_id, billing_method, unit_price, billing_cycle, effective_from, is_active, created_at) VALUES
          ('cr-001', 'ci-001', 'by_area',  2.80,  'monthly',  '2024-01-01', true, NOW()),
          ('cr-002', 'ci-002', 'by_unit',  15.00, 'monthly',  '2024-01-01', true, NOW());
    END IF;

    -- 3. 用户/房产/业主
    IF NOT EXISTS (SELECT 1 FROM users WHERE id = 'usr-001') THEN
        INSERT INTO users (id, username, phone, hashed_password, full_name, role, is_active, is_approved, created_at, updated_at) VALUES
          ('usr-001', 'admin', '13800000000', '$2b$12$pq16Zvt0AZjFVLfV.dnREuB.NpgZqqO6wl3YfxiQaQ60maEyaD99G', '系统管理员', 'admin', true, true, NOW(), NOW()),
          ('usr-002', 'manager', '13800000001', '$2b$12$pq16Zvt0AZjFVLfV.dnREuB.NpgZqqO6wl3YfxiQaQ60maEyaD99G', '物业经理', 'manager', true, true, NOW(), NOW()),
          ('usr-003', 'staff', '13800000002', '$2b$12$pq16Zvt0AZjFVLfV.dnREuB.NpgZqqO6wl3YfxiQaQ60maEyaD99G', '王师傅', 'staff', true, true, NOW(), NOW()),
          ('usr-004', 'owner_demo', '13833333333', '$2b$12$pq16Zvt0AZjFVLfV.dnREuB.NpgZqqO6wl3YfxiQaQ60maEyaD99G', '张业主', 'owner', true, true, NOW(), NOW());
    END IF;

    IF NOT EXISTS (SELECT 1 FROM properties WHERE id = 'prop-001') THEN
        INSERT INTO properties (id, building, unit, room_number, property_type, area, floor, created_at, updated_at) VALUES
          ('prop-001', 'A栋', '1单元', '101', 'residential', 120.5, 1, NOW(), NOW()),
          ('prop-002', 'A栋', '1单元', '102', 'residential', 89.0, 1, NOW(), NOW());
        
        INSERT INTO owners (id, user_id, name, phone, id_card, created_at) VALUES
          ('owner-001', 'usr-004', '张业主', '13833333333', '110105199001011234', NOW());
        
        INSERT INTO owner_properties (id, owner_id, property_id, is_primary) VALUES
          ('op-001', 'owner-001', 'prop-001', true);
    END IF;

    -- 4. 巡检、保洁、绿化 (QA)
    IF NOT EXISTS (SELECT 1 FROM inspection_tasks WHERE id = 'insp-001') THEN
        INSERT INTO inspection_tasks (id, task_type, title, description, target_location, location_name, allowed_radius, worker_id, scheduled_date, status, created_at) VALUES
          ('insp-001', 'cleaning', '楼道清扫任务', '每日例行楼道清扫', ST_SetSRID(ST_MakePoint(116.4, 39.9), 4326), '1号楼', 50.0, 'usr-003', NOW(), 'completed', NOW()),
          ('insp-002', 'greenery', '绿化修剪', '中心花园灌木修剪', ST_SetSRID(ST_MakePoint(116.4, 39.9), 4326), '中心花园', 50.0, 'usr-003', NOW(), 'completed', NOW()),
          ('insp-003', 'security', '周界巡逻', '园区外围监控死角巡查', ST_SetSRID(ST_MakePoint(116.4, 39.9), 4326), '园区周界', 50.0, 'usr-003', NOW(), 'pending', NOW());

        INSERT INTO qa_inspections (id, task_id, worker_id, location_geom, distance_to_target, location_verified, image_url, ai_score, ai_evaluation_summary, ai_deduction_reasons, created_at) VALUES
          ('qa-001', 'insp-001', 'usr-003', ST_SetSRID(ST_MakePoint(116.4, 39.9), 4326), 0.1, true, 'https\\://example.com/c1.jpg', 98, '地面整洁', '[]', NOW()),
          ('qa-002', 'insp-002', 'usr-003', ST_SetSRID(ST_MakePoint(116.4, 39.9), 4326), 0.2, true, 'https\\://example.com/g1.jpg', 85, '修剪平齐', '[]', NOW());
    END IF;

    -- 5. 装修管理
    IF NOT EXISTS (SELECT 1 FROM renovation_applications WHERE id = 'reno-001') THEN
        INSERT INTO renovation_applications (id, application_number, property_id, applicant_id, renovation_description, planned_start_date, planned_end_date, review_status, created_at, updated_at) VALUES
          ('reno-001', 'RE001', 'prop-001', 'usr-004', '水电改造工程', '2026-04-01', '2026-05-01', 'approved', NOW(), NOW());
    END IF;

    -- 6. 舆情监控
    IF NOT EXISTS (SELECT 1 FROM sentiment_logs WHERE id = 'sent-001') THEN
        INSERT INTO sentiment_logs (id, source, original_text, sentiment_score, sentiment_level, created_at) VALUES
          ('sent-001', 'app', '服务很到位', 0.9, 'positive', NOW()),
          ('sent-002', 'web', '电梯经常停', -0.7, 'negative', NOW());
    END IF;

    -- 7. 公告
    IF NOT EXISTS (SELECT 1 FROM notices WHERE id = 'not-001') THEN
        INSERT INTO notices (id, title, content, notice_type, priority, status, creator_id, publish_time, created_at, updated_at) VALUES
          ('not-001', '停水通知', '因维修停水', 'maintenance', 'high', 'published', 'usr-001', NOW(), NOW(), NOW());
    END IF;

    -- 8. 账单
    IF NOT EXISTS (SELECT 1 FROM bills WHERE id = 'bill-001') THEN
        INSERT INTO bills (id, bill_number, community_id, property_id, owner_id, billing_period_start, billing_period_end, total_amount, paid_amount, late_fee, discount_amount, status, due_date, idempotency_key, created_at, updated_at) VALUES
          ('bill-001', 'BL001', 'comm-001', 'prop-001', 'owner-001', '2026-03-01', '2026-03-31', 350.00, 0.00, 0.00, 0.00, 'pending', '2026-04-10', 'idem-1', NOW(), NOW());
    END IF;

    RAISE NOTICE '数据初始化核心逻辑执行完成';
END $$;
"""

async def seed_demo_data(db: AsyncSession) -> None:
    """初始化示例数据。"""
    try:
        # SQL 部分使用 text() 时，如果包含 URL 的冒号，必须用 \\: 转义
        await db.execute(text(FULL_SEED_SQL))
        await db.commit()
        logger.info("SQL 基础数据初始化完成")
        
        # RAG 知识库部分 (使用 ORM 插入，无需转义冒号)
        knowledge_exists = (await db.execute(select(PropertyKnowledge).limit(1))).first()
        if not knowledge_exists:
            items = [
                {"title": "物业费标准", "category": "财务", "content": "住宅 2.8 元/平/月"},
                {"title": "装修指南", "category": "装修", "content": "08:30-18:00 施工"},
                {"title": "停车收费", "category": "停车", "content": "月租 300 元"}
            ]
            for item in items:
                await create_knowledge(db, KnowledgeCreate(**item))
            await db.commit()
            logger.info(f"知识库数据插入完毕: {len(items)} 条")
    except Exception as e:
        logger.error(f"初始化失败: {e}")
        await db.rollback()
        raise e
