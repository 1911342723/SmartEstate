"""
房产与业主领域模型。
包含房产信息、业主-房产绑定关系、物业知识库(RAG)。
"""

from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import String, Integer, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class Property(Base):
    """房产信息表。"""

    __tablename__ = "properties"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    # 楼栋/单元/户号
    building: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    unit: Mapped[str] = mapped_column(String(16), nullable=False)
    room_number: Mapped[str] = mapped_column(String(16), nullable=False)
    # 物业类型
    property_type: Mapped[str] = mapped_column(String(20), nullable=False, default="residential")
    # 面积 (平方米)
    area: Mapped[float] = mapped_column(Float, nullable=False)
    # 楼层
    floor: Mapped[int] = mapped_column(Integer, nullable=False)
    # 空间坐标
    location: Mapped[str | None] = mapped_column(Geometry("POINT", srid=4326), nullable=True)
    # 户型原始图纸 URL
    floor_plan_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    @property
    def latitude(self) -> float | None:
        return None

    @property
    def longitude(self) -> float | None:
        return None

    # 关系
    owners: Mapped[list["OwnerProperty"]] = relationship(back_populates="property_")


class Owner(Base):
    """业主信息表(可关联 User)。"""

    __tablename__ = "owners"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    id_card: Mapped[str | None] = mapped_column(String(18), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # 关系
    properties: Mapped[list["OwnerProperty"]] = relationship(back_populates="owner")


class OwnerProperty(Base):
    """业主-房产绑定关系表(多对多)。"""

    __tablename__ = "owner_properties"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    owner_id: Mapped[str] = mapped_column(String(36), ForeignKey("owners.id"), nullable=False, index=True)
    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    is_primary: Mapped[bool] = mapped_column(default=True)

    # 关系
    owner: Mapped["Owner"] = relationship(back_populates="properties")
    property_: Mapped["Property"] = relationship(back_populates="owners")


class PropertyKnowledge(Base):
    """物业知识库(用于 RAG 向量检索)。"""

    __tablename__ = "property_knowledge"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    # pgvector 向量嵌入
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1024), nullable=True)
    # 元数据
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
