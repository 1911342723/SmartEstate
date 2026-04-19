"""
共享工具函数。
禁止使用 Python 内置 hash() 生成持久化 ID。
"""

import hashlib
import time
import uuid
from datetime import datetime, timezone


def generate_uuid() -> str:
    """生成标准 UUID v4。"""
    return str(uuid.uuid4())


def surreal_id_to_numeric(surreal_id: str) -> int:
    """
    将字符串 ID 转换为确定性数值。
    使用 MD5 确保跨进程/跨平台一致性。
    禁止使用 Python 内置 hash()。
    """
    md5_hash = hashlib.md5(surreal_id.encode("utf-8")).hexdigest()
    return int(md5_hash[:15], 16)


def deterministic_hash(content: str) -> str:
    """生成确定性 MD5 哈希值。"""
    return hashlib.md5(content.encode("utf-8")).hexdigest()


def generate_hash_chain(previous_hash: str, data: str) -> str:
    """
    生成哈希链(用于财务流水不可篡改校验)。
    类似区块链模式: hash(previous_hash + data)。
    """
    combined = f"{previous_hash}:{data}"
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()


def utc_now() -> datetime:
    """获取当前 UTC 时间(带时区信息)。"""
    return datetime.now(timezone.utc)


def generate_order_number(prefix: str = "WO") -> str:
    """
    生成业务单号。
    格式: {prefix}{年月日}{时间戳后6位}
    """
    now = datetime.now()
    date_part = now.strftime("%Y%m%d")
    time_part = str(int(time.time() * 1000))[-6:]
    return f"{prefix}{date_part}{time_part}"
