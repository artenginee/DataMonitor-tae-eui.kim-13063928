"""공통 데이터 모델 — Sample, Order, ProductionJob, OrderStatus"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class OrderStatus(Enum):
    RESERVED  = "RESERVED"
    REJECTED  = "REJECTED"
    PRODUCING = "PRODUCING"
    CONFIRMED = "CONFIRMED"
    RELEASE   = "RELEASE"


class StockStatus(Enum):
    """모니터링 전용 재고 상태 — POC #1에는 없고 POC #3에서 추가된 개념"""
    SURPLUS  = "여유"   # 주문 대비 재고 충분
    SHORT    = "부족"   # 주문 대비 재고 부족
    DEPLETED = "고갈"   # 재고 == 0


# ---------------------------------------------------------------------------
# Domain models  (POC #1 models/ 와 동일한 필드 구조)
# ---------------------------------------------------------------------------

@dataclass
class Sample:
    """POC #1: models/sample.py"""
    sample_id: str
    name: str
    avg_production_time: float  # 단위: 시간/개
    yield_rate: float           # 수율 0.0 ~ 1.0
    inventory: int = 0          # 재고량 (POC #1 필드명 그대로)


@dataclass
class Order:
    """POC #1: models/order.py"""
    order_id: str
    sample_id: str
    customer_name: str
    quantity: int
    status: OrderStatus = OrderStatus.RESERVED
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ProductionJob:
    """
    POC #1: models/production_job.py
    생산 라인의 작업 단위 (현재 실행 중이거나 대기 중).
    """
    job_id: str
    order_id: str
    sample_id: str
    shortfall: int               # 부족분 (주문량 - 현재 재고)
    actual_production_qty: int   # 실 생산량 = shortfall / yield_rate * 0.9 (올림)
    total_production_time: float # 총 생산시간 (시간) = avg_production_time * actual_production_qty
    produced_qty: int = 0
    enqueued_at: datetime = field(default_factory=datetime.now)
    is_in_progress: bool = False


# ---------------------------------------------------------------------------
# Monitoring-only aggregates  (POC #3 전용, POC #1/#2 에는 없음)
# ---------------------------------------------------------------------------

@dataclass
class SampleStockInfo:
    """재고 현황 집계 — 모니터링 대시보드용"""
    sample: Sample
    total_ordered: int      # 유효 주문의 총 주문량 (RESERVED + PRODUCING + CONFIRMED)
    stock_status: StockStatus


@dataclass
class MonitorSnapshot:
    """모니터링 대시보드가 한 번에 표시하는 시스템 전체 상태 스냅샷"""
    timestamp: datetime
    order_counts: dict              # Dict[OrderStatus, int]
    sample_stock_info: List[SampleStockInfo]
    current_production: Optional[ProductionJob]
    production_queue: List[ProductionJob]   # FIFO 대기열
    orders_by_status: dict          # Dict[OrderStatus, List[Order]]
