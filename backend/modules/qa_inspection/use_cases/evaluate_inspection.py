"""
巡检 AI 评估(Vision LLM + GPS 防作弊)。
"""

import logging
from collections.abc import AsyncGenerator

from geoalchemy2.functions import ST_Distance, ST_MakePoint, ST_Transform, ST_SetSRID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.ai_client import create_vision_completion
from infrastructure.event_bus import EventBus, EventType, SSEEvent
from modules.qa_inspection.domain.models import InspectionTask, QAInspection
from modules.qa_inspection.schemas import InspectionSubmit

logger = logging.getLogger(__name__)


async def evaluate_stream(
    db: AsyncSession,
    data: InspectionSubmit,
    worker_id: str,
    event_bus: EventBus,
) -> AsyncGenerator[str, None]:
    """巡检 AI 评估流式输出: 位置校验 + 视觉评分。"""
    try:
        # Step 1: 获取任务信息
        yield SSEEvent(EventType.AGENT_STEP, "正在获取巡检任务信息...").to_sse()

        stmt = select(InspectionTask).where(InspectionTask.id == data.task_id)
        result = await db.execute(stmt)
        task = result.scalar_one_or_none()
        if not task:
            yield SSEEvent(EventType.ERROR, "Task not found").to_sse()
            return

        # Step 2: GPS 防作弊校验
        yield SSEEvent(EventType.AGENT_STEP, "正在校验打卡位置(GPS 防作弊)...").to_sse()

        check_point = ST_SetSRID(ST_MakePoint(data.longitude, data.latitude), 4326)
        # 计算实际距离(米)
        distance_query = select(
            ST_Distance(
                ST_Transform(ST_SetSRID(task.target_location, 4326), 3857),
                ST_Transform(check_point, 3857),
            )
        )
        dist_result = await db.execute(distance_query)
        distance = dist_result.scalar() or 0
        location_verified = distance <= task.allowed_radius

        status_text = f"距离目标点 {distance:.1f} 米"
        if location_verified:
            status_text += " (验证通过)"
        else:
            status_text += f" (超出允许范围 {task.allowed_radius} 米)"

        yield SSEEvent(EventType.STATUS, status_text).to_sse()

        # Step 3: AI 视觉评估
        yield SSEEvent(EventType.AGENT_STEP, "正在进行 AI 视觉质量评估...").to_sse()

        prompt = (
            f"You are a property inspection quality evaluator. "
            f"Inspection type: {task.task_type}. Location: {task.location_name}. "
            f"Please evaluate this image based on: "
            f"1) Cleanliness (no visible trash, stains, water marks) "
            f"2) Orderliness (items properly placed, no obstructions) "
            f"3) Maintenance quality (plants trimmed, facilities functional). "
            f"Give a score from 1-5 and list deduction reasons. "
            f"Respond in JSON: {{\"score\": int, \"summary\": str, \"deductions\": [str]}}. "
            f"Respond in Chinese."
        )

        response = await create_vision_completion(
            image_url=data.image_url,
            prompt=prompt,
        )

        ai_result_text = response.choices[0].message.content if response.choices else ""
        yield SSEEvent(EventType.TEXT_DELTA, ai_result_text).to_sse()

        # Step 4: 保存巡检记录
        yield SSEEvent(EventType.AGENT_STEP, "正在保存巡检记录...").to_sse()

        inspection = QAInspection(
            task_id=data.task_id,
            worker_id=worker_id,
            location_geom=check_point,
            distance_to_target=distance,
            location_verified=location_verified,
            image_url=data.image_url,
            image_exif=data.image_exif,
            ai_evaluation_summary=ai_result_text,
        )
        db.add(inspection)

        task.status = "completed"
        await db.flush()
        await db.commit()

        yield SSEEvent(EventType.DONE, "completed").to_sse()

    except Exception as e:
        logger.error(f"Inspection evaluation failed: {e}")
        yield SSEEvent(EventType.ERROR, str(e)).to_sse()
