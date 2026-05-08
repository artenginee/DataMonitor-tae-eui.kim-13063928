"""monitor/panels/ 패널 렌더링 통합 테스트"""
import re
import pytest

from adapters.mock_adapter import MockDataProvider
from interfaces.models import OrderStatus
from monitor.panels.inventory_panel import render_inventory
from monitor.panels.order_panel import render_order_list, render_order_summary
from monitor.panels.production_panel import render_production

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def strip_ansi(s: str) -> str:
    return _ANSI_RE.sub("", s)


@pytest.fixture(scope="module")
def snapshot():
    return MockDataProvider().get_snapshot()


# ── Order Panel ───────────────────────────────────────────────────────────────

class TestOrderSummaryPanel:
    def test_contains_all_active_statuses(self, snapshot):
        output = strip_ansi(render_order_summary(snapshot))
        for status in ("RESERVED", "PRODUCING", "CONFIRMED", "RELEASE"):
            assert status in output, f"{status}가 요약 패널에 없음"

    def test_does_not_show_rejected(self, snapshot):
        # REJECTED 는 모니터링 대상 외
        output = strip_ansi(render_order_summary(snapshot))
        assert "REJECTED" not in output

    def test_total_count_correct(self, snapshot):
        output = strip_ansi(render_order_summary(snapshot))
        active = [
            OrderStatus.RESERVED, OrderStatus.PRODUCING,
            OrderStatus.CONFIRMED, OrderStatus.RELEASE,
        ]
        expected = sum(snapshot.order_counts.get(s, 0) for s in active)
        assert str(expected) in output

    def test_returns_string(self, snapshot):
        assert isinstance(render_order_summary(snapshot), str)


class TestOrderListPanel:
    def test_contains_order_ids(self, snapshot):
        output = strip_ansi(render_order_list(snapshot))
        for status in (OrderStatus.RESERVED, OrderStatus.PRODUCING,
                       OrderStatus.CONFIRMED, OrderStatus.RELEASE):
            for order in snapshot.orders_by_status.get(status, []):
                assert order.order_id in output

    def test_contains_customer_names(self, snapshot):
        output = strip_ansi(render_order_list(snapshot))
        for status in (OrderStatus.RESERVED,):
            for order in snapshot.orders_by_status.get(status, []):
                assert order.customer_name in output

    def test_empty_snapshot_returns_string(self):
        from unittest.mock import MagicMock
        from interfaces.models import MonitorSnapshot
        from datetime import datetime
        empty = MonitorSnapshot(
            timestamp=datetime.now(),
            order_counts={s: 0 for s in OrderStatus},
            sample_stock_info=[],
            current_production=None,
            production_queue=[],
            orders_by_status={s: [] for s in OrderStatus},
        )
        result = render_order_list(empty)
        assert isinstance(result, str)
        assert len(result) > 0


# ── Inventory Panel ───────────────────────────────────────────────────────────

class TestInventoryPanel:
    def test_contains_all_sample_ids(self, snapshot):
        output = strip_ansi(render_inventory(snapshot))
        for info in snapshot.sample_stock_info:
            assert info.sample.sample_id in output

    def test_contains_stock_statuses(self, snapshot):
        output = strip_ansi(render_inventory(snapshot))
        statuses_present = {info.stock_status.value for info in snapshot.sample_stock_info}
        for sv in statuses_present:
            assert sv in output

    def test_contains_inventory_numbers(self, snapshot):
        output = strip_ansi(render_inventory(snapshot))
        for info in snapshot.sample_stock_info:
            assert str(info.sample.inventory) in output

    def test_contains_legend(self, snapshot):
        output = strip_ansi(render_inventory(snapshot))
        assert "여유" in output
        assert "부족" in output
        assert "고갈" in output

    def test_returns_string(self, snapshot):
        assert isinstance(render_inventory(snapshot), str)


# ── Production Panel ──────────────────────────────────────────────────────────

class TestProductionPanel:
    def test_shows_current_job_id(self, snapshot):
        output = strip_ansi(render_production(snapshot))
        if snapshot.current_production:
            assert snapshot.current_production.job_id in output

    def test_shows_no_job_message_when_none(self):
        from interfaces.models import MonitorSnapshot
        from datetime import datetime
        empty = MonitorSnapshot(
            timestamp=datetime.now(),
            order_counts={s: 0 for s in OrderStatus},
            sample_stock_info=[],
            current_production=None,
            production_queue=[],
            orders_by_status={s: [] for s in OrderStatus},
        )
        output = strip_ansi(render_production(empty))
        assert "없음" in output

    def test_shows_queue_jobs(self, snapshot):
        output = strip_ansi(render_production(snapshot))
        for job in snapshot.production_queue:
            assert job.job_id in output

    def test_shows_progress_bar(self, snapshot):
        if snapshot.current_production:
            output = render_production(snapshot)  # ANSI 포함
            assert "█" in output or "░" in output

    def test_returns_string(self, snapshot):
        assert isinstance(render_production(snapshot), str)


# ── 통합: 모든 패널의 출력이 printable ───────────────────────────────────────

class TestPanelsPrintable:
    def test_all_panels_produce_non_empty_output(self, snapshot):
        panels = [
            render_order_summary(snapshot),
            render_order_list(snapshot),
            render_inventory(snapshot),
            render_production(snapshot),
        ]
        for panel in panels:
            assert panel.strip(), "패널 출력이 비어있습니다"

    def test_all_panels_are_multiline(self, snapshot):
        """각 패널은 헤더+본문 구조로 최소 2줄 이상이어야 합니다."""
        for fn in (render_order_summary, render_inventory, render_production):
            lines = fn(snapshot).split("\n")
            assert len(lines) >= 2, f"{fn.__name__} 출력이 한 줄뿐입니다"
