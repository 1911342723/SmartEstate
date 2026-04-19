"""
全局枚举定义。
"""

from enum import Enum


class WorkOrderStatus(str, Enum):
    """工单状态。"""
    PENDING = "pending"                # 待分配
    ASSIGNED = "assigned"              # 已派单
    IN_PROGRESS = "in_progress"        # 进行中
    COMPLETED = "completed"            # 已完成
    REVIEWED = "reviewed"              # 已评价
    CANCELLED = "cancelled"            # 已取消


class WorkOrderPriority(str, Enum):
    """工单优先级。"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class FaultCategory(str, Enum):
    """故障分类。"""
    PLUMBING = "plumbing"              # 水管
    ELECTRICAL = "electrical"          # 电路
    STRUCTURAL = "structural"          # 结构
    HVAC = "hvac"                      # 暖通空调
    ELEVATOR = "elevator"             # 电梯
    FIRE_SAFETY = "fire_safety"        # 消防
    LANDSCAPING = "landscaping"        # 绿化
    CLEANING = "cleaning"             # 保洁
    SECURITY = "security"             # 安防
    OTHER = "other"


class SeverityLevel(str, Enum):
    """严重程度。"""
    MINOR = "minor"                    # 轻微
    MODERATE = "moderate"              # 中等
    SEVERE = "severe"                  # 严重
    CRITICAL = "critical"              # 紧急


class RenovationStatus(str, Enum):
    """装修申请审核状态。"""
    SUBMITTED = "submitted"            # 已提交
    AI_REVIEWING = "ai_reviewing"      # AI 审核中
    AI_APPROVED = "ai_approved"        # AI 初审通过
    AI_REJECTED = "ai_rejected"        # AI 初审拒绝
    MANUAL_REVIEW = "manual_review"    # 人工复审
    APPROVED = "approved"              # 审核通过
    REJECTED = "rejected"              # 审核拒绝


class InspectionType(str, Enum):
    """巡检类型。"""
    CLEANING = "cleaning"              # 保洁
    GREENERY = "greenery"              # 绿化
    SECURITY = "security"              # 安防
    FACILITY = "facility"              # 设施


class SentimentLevel(str, Enum):
    """舆情等级。"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    CRITICAL = "critical"              # 严重负面, 需预警


class PropertyType(str, Enum):
    """物业类型。"""
    RESIDENTIAL = "residential"        # 住宅
    COMMERCIAL = "commercial"          # 商业
    PARKING = "parking"                # 车位
    STORAGE = "storage"                # 储藏室


class UserRole(str, Enum):
    """用户角色。"""
    OWNER = "owner"                    # 业主
    TENANT = "tenant"                  # 租客
    STAFF = "staff"                    # 物业员工
    MANAGER = "manager"                # 物业经理
    ADMIN = "admin"                    # 系统管理员
    MAINTENANCE = "maintenance"        # 维修工
    SECURITY = "security"              # 保安
    CUSTOMER_SERVICE = "cs"            # 客服
    COMMITTEE = "committee"            # 业委会


class BillStatus(str, Enum):
    """账单状态。"""
    PENDING = "pending"
    PARTIAL_PAID = "partial_paid"
    PAID = "paid"
    OVERDUE = "overdue"
    VOID = "void"


class PaymentMethod(str, Enum):
    """支付方式。"""
    WECHAT = "wechat"
    ALIPAY = "alipay"
    BANK_CARD = "bank_card"
    CASH = "cash"
    PREPAID = "prepaid"


class PaymentStatus(str, Enum):
    """支付状态。"""
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"


class ParkingSpaceType(str, Enum):
    """车位类型。"""
    FIXED = "fixed"
    TEMPORARY = "temporary"
    SHARED = "shared"
    MONTHLY = "monthly"


class ParkingSpaceStatus(str, Enum):
    """车位状态。"""
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    RESERVED = "reserved"
    MAINTENANCE = "maintenance"


class AccessMethod(str, Enum):
    """门禁开门方式。"""
    FACE = "face"
    CARD = "card"
    QR = "qr"
    ALL = "all"


class BlacklistStatus(str, Enum):
    """黑名单状态。"""
    ACTIVE = "active"
    REMOVED = "removed"


class LeaseStatus(str, Enum):
    """租约状态。"""
    ACTIVE = "active"
    EXPIRED = "expired"
    TERMINATED = "terminated"


class BillingMethod(str, Enum):
    """计费方式。"""
    BY_AREA = "by_area"
    BY_UNIT = "by_unit"
    BY_METER = "by_meter"
    FIXED = "fixed"
