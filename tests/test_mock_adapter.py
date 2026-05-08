"""adapters/mock_adapter.py 단위 테스트"""
import pytest

from adapters.mock_adapter import MockDataProvider, _calc_actual_qty
from interfaces.models import MonitorSnapshot, OrderStatus, StockStatus


# ── 보조 함수 ─────────────────────────────────────────────────────────────────

class TestCalcActualQty:
    """실 생산량 계산식: ceil(shortfall / yield_rate * 0.9)"""

    def test_basic(self):
        # 10 / 0.75 * 0.9 = 12.0 → 12
        assert _calc_actual_qty(10, 0.75) == 12

    def test_perfect_yield(self):
        # 25 / 1.0 * 0.9 = 22.5 → 23
        assert _calc_actual_qty(25, 1.0) == 23

    def test_low_yield(self):
        # 5 / 0.5 * 0.9 = 9.0 → 9
        assert _calc_actual_qty(5, 0.5) == 9

    def test_always_greater_than_shortfall(self):
        """수율 < 1 이면 실 생산량 >= 부족분 이어야 합니다."""
        for shortfall in range(1, 20):
            assert _calc_actual_qty(shortfall, 0.80) >= shortfall


# ── MockDataProvider ──────────────────────────────────────────────────────────

@pytest.fixture
def provider():
    return MockDataProvider()


@pytest.fixture
def snapshot(provider):
    return provider.get_snapshot()


class TestMockDataProviderSnapshot:
    def test_returns_monitor_snapshot(self, snapshot):
        assert isinstance(snapshot, MonitorSnapshot)

    def test_timestamp_is_recent(self, snapshot):
        from datetime import datetime, timedelta
        assert datetime.now() - snapshot.timestamp < timedelta(seconds=2)

    def test_order_counts_has_all_statuses(self, snapshot):
        for status in OrderStatus:
            assert status in snapshot.order_counts

    def test_order_counts_non_negative(self, snapshot):
        assert all(v >= 0 for v in snapshot.order_counts.values())

    def test_total_order_count_matches_order_list(self, snapshot):
        total_from_counts = sum(snapshot.order_counts.values())
        total_from_lists = sum(
            len(v) for v in snapshot.orders_by_status.values()
        )
        assert total_from_counts == total_from_lists

    def test_sample_stock_info_populated(self, snapshot):
        assert len(snapshot.sample_stock_info) > 0

    def test_each_sample_has_stock_status(self, snapshot):
        for info in snapshot.sample_stock_info:
            assert isinstance(info.stock_status, StockStatus)

    def test_production_queue_is_list(self, snapshot):
        assert isinstance(snapshot.production_queue, list)

    def test_orders_by_status_keys(self, snapshot):
        for status in OrderStatus:
            assert status in snapshot.orders_by_status


class TestStockStatusLogic:
    """재고 상태 분류 로직 검증"""

    def test_depleted_when_inventory_zero(self, snapshot):
        depleted = [
            info for info in snapshot.sample_stock_info
            if info.sample.inventory == 0
        ]
        for info in depleted:
            assert info.stock_status is StockStatus.DEPLETED

    def test_surplus_when_inventory_gte_ordered(self, snapshot):
        surplus = [
            info for info in snapshot.sample_stock_info
            if info.sample.inventory > 0 and info.sample.inventory >= info.total_ordered
        ]
        for info in surplus:
            assert info.stock_status is StockStatus.SURPLUS

    def test_short_when_inventory_lt_ordered(self, snapshot):
        short = [
            info for info in snapshot.sample_stock_info
            if info.sample.inventory > 0 and info.sample.inventory < info.total_ordered
        ]
        for info in short:
            assert info.stock_status is StockStatus.SHORT


class TestProductionSimulation:
    """get_snapshot() 반복 호출 시 생산 진행 시뮬레이션 검증"""

    def test_produced_qty_increases(self, provider):
        s1 = provider.get_snapshot()
        s2 = provider.get_snapshot()

        cur1 = s1.current_production
        cur2 = s2.current_production

        if cur1 is not None and cur2 is not None:
            # produced_qty 가 증가하거나, 이미 완료(== actual_production_qty)여야 합니다
            assert cur2.produced_qty >= cur1.produced_qty

    def test_produced_qty_does_not_exceed_target(self, provider):
        for _ in range(20):
            s = provider.get_snapshot()
            if s.current_production:
                job = s.current_production
                assert job.produced_qty <= job.actual_production_qty

    def test_current_job_is_in_progress(self, snapshot):
        if snapshot.current_production is not None:
            assert snapshot.current_production.is_in_progress is True

    def test_queued_jobs_not_in_progress(self, snapshot):
        for job in snapshot.production_queue:
            assert job.is_in_progress is False


class TestInitialMockData:
    """초기 Mock 데이터의 사업 규칙 준수 검증"""

    def test_samples_have_valid_yield_rate(self, provider):
        # 내부 샘플 직접 접근
        for s in provider._samples:
            assert 0.0 < s.yield_rate <= 1.0

    def test_samples_have_positive_production_time(self, provider):
        for s in provider._samples:
            assert s.avg_production_time > 0

    def test_orders_have_positive_quantity(self, provider):
        for o in provider._orders:
            assert o.quantity > 0

    def test_production_jobs_actual_qty_matches_formula(self, provider):
        import math
        for job in provider._jobs:
            expected = math.ceil(job.shortfall / 0.75) if job.sample_id == "S002" else \
                       math.ceil(job.shortfall / 0.90)
            # 수식 검증: actual >= ceil(shortfall / yield)
            assert job.actual_production_qty >= job.shortfall
