"""Mock 데이터 제공자 — POC #3 단독 실행용"""
import math
from datetime import datetime, timedelta

from interfaces.data_provider import IMonitorDataProvider
from interfaces.models import (
    MonitorSnapshot, Order, OrderStatus, ProductionJob,
    Sample, SampleStockInfo, StockStatus,
)

# 대시보드 갱신 1회당 시뮬레이션 생산 진행량 (단위: 개)
_PROD_PROGRESS_PER_TICK = 1

# 실 생산량 계산: shortfall / yield_rate * 0.9 (올림)
def _calc_actual_qty(shortfall: int, yield_rate: float) -> int:
    return math.ceil(shortfall / yield_rate * 0.9)


class MockDataProvider(IMonitorDataProvider):
    """
    더미 데이터로 시스템 상태를 시뮬레이션합니다.
    get_snapshot() 호출마다 생산 진행도가 _PROD_PROGRESS_PER_TICK 씩 증가합니다.
    """

    def __init__(self) -> None:
        self._samples  = self._init_samples()
        self._orders   = self._init_orders()
        self._jobs     = self._init_jobs()

    # ------------------------------------------------------------------
    # IMonitorDataProvider
    # ------------------------------------------------------------------
    def get_snapshot(self) -> MonitorSnapshot:
        self._tick_production()

        order_counts: dict = {s: 0 for s in OrderStatus}
        orders_by_status: dict = {s: [] for s in OrderStatus}
        for order in self._orders:
            order_counts[order.status] += 1
            orders_by_status[order.status].append(order)

        sample_stock_info = [
            self._build_stock_info(s, orders_by_status) for s in self._samples
        ]

        current = next((j for j in self._jobs if j.is_in_progress), None)
        queue   = [j for j in self._jobs if not j.is_in_progress]

        return MonitorSnapshot(
            timestamp=datetime.now(),
            order_counts=order_counts,
            sample_stock_info=sample_stock_info,
            current_production=current,
            production_queue=queue,
            orders_by_status=orders_by_status,
        )

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------
    def _tick_production(self) -> None:
        """실행 중인 작업의 produced_qty 를 증가시켜 실시간 변화를 시뮬레이션."""
        for job in self._jobs:
            if job.is_in_progress and job.produced_qty < job.actual_production_qty:
                job.produced_qty = min(
                    job.produced_qty + _PROD_PROGRESS_PER_TICK,
                    job.actual_production_qty,
                )
                break

    def _build_stock_info(
        self, sample: Sample, orders_by_status: dict
    ) -> SampleStockInfo:
        active = (OrderStatus.RESERVED, OrderStatus.PRODUCING, OrderStatus.CONFIRMED)
        total_ordered = sum(
            o.quantity
            for status in active
            for o in orders_by_status.get(status, [])
            if o.sample_id == sample.sample_id
        )
        if sample.inventory == 0:
            stock_status = StockStatus.DEPLETED
        elif sample.inventory >= total_ordered:
            stock_status = StockStatus.SURPLUS
        else:
            stock_status = StockStatus.SHORT
        return SampleStockInfo(sample=sample, total_ordered=total_ordered,
                               stock_status=stock_status)

    # ------------------------------------------------------------------
    # Initial mock data  (POC #1 필드명 기준)
    # ------------------------------------------------------------------
    @staticmethod
    def _init_samples() -> list:
        return [
            Sample("S001", "실리콘 웨이퍼 A",   avg_production_time=0.25, yield_rate=0.85, inventory=150),
            Sample("S002", "갈륨 아세나이드 B",  avg_production_time=0.42, yield_rate=0.75, inventory=30),
            Sample("S003", "인화 인듐 C",        avg_production_time=0.33, yield_rate=0.90, inventory=0),
            Sample("S004", "질화 갈륨 D",        avg_production_time=0.30, yield_rate=0.80, inventory=80),
        ]

    @staticmethod
    def _init_orders() -> list:
        now = datetime.now()
        return [
            Order("O001", "S001", "삼성전자",    50,  OrderStatus.RESERVED,
                  now - timedelta(hours=2)),
            Order("O002", "S002", "SK하이닉스",  40,  OrderStatus.PRODUCING,
                  now - timedelta(hours=5)),
            Order("O003", "S001", "LG전자",     100,  OrderStatus.CONFIRMED,
                  now - timedelta(days=1)),
            Order("O004", "S003", "현대전자",    25,  OrderStatus.RESERVED,
                  now - timedelta(hours=1)),
            Order("O005", "S004", "인텔코리아",  60,  OrderStatus.CONFIRMED,
                  now - timedelta(days=2)),
            Order("O006", "S002", "AMD코리아",   20,  OrderStatus.RELEASE,
                  now - timedelta(days=3)),
            Order("O007", "S001", "마이크론",    30,  OrderStatus.RESERVED,
                  now - timedelta(minutes=30)),
        ]

    @staticmethod
    def _init_jobs() -> list:
        now = datetime.now()
        # O002: S002 재고30, 주문40 → 부족분10, 실생산 = ceil(10/0.75*0.9)=12
        # avg_production_time=0.42h/개 → total=12*0.42=5.04h
        shortfall_1 = 10
        aq_1 = _calc_actual_qty(shortfall_1, 0.75)   # 12
        tt_1 = round(aq_1 * 0.42, 2)                  # 5.04h

        # O004: S003 재고0, 주문25 → 부족분25, 실생산 = ceil(25/0.90*0.9)=25
        shortfall_2 = 25
        aq_2 = _calc_actual_qty(shortfall_2, 0.90)   # 25
        tt_2 = round(aq_2 * 0.33, 2)                  # 8.25h

        return [
            ProductionJob(
                job_id="J001",
                order_id="O002",
                sample_id="S002",
                shortfall=shortfall_1,
                actual_production_qty=aq_1,
                total_production_time=tt_1,
                produced_qty=8,
                enqueued_at=now - timedelta(hours=3),
                is_in_progress=True,
            ),
            ProductionJob(
                job_id="J002",
                order_id="O004",
                sample_id="S003",
                shortfall=shortfall_2,
                actual_production_qty=aq_2,
                total_production_time=tt_2,
                produced_qty=0,
                enqueued_at=now - timedelta(hours=1),
                is_in_progress=False,
            ),
        ]
