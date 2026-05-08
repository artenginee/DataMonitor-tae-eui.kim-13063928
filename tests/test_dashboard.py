"""monitor/dashboard.py 단위 테스트"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

from adapters.mock_adapter import MockDataProvider
from interfaces.models import MonitorSnapshot, OrderStatus
from monitor.dashboard import Dashboard, View


@pytest.fixture
def mock_snapshot():
    return MonitorSnapshot(
        timestamp=datetime.now(),
        order_counts={s: 0 for s in OrderStatus},
        sample_stock_info=[],
        current_production=None,
        production_queue=[],
        orders_by_status={s: [] for s in OrderStatus},
    )


@pytest.fixture
def mock_provider(mock_snapshot):
    provider = MagicMock()
    provider.get_snapshot.return_value = mock_snapshot
    return provider


@pytest.fixture
def dashboard(mock_provider):
    return Dashboard(mock_provider, refresh_interval=1)


class TestDashboardInit:
    def test_default_view_is_all(self, dashboard):
        assert dashboard._view == View.ALL

    def test_refresh_interval_set(self, dashboard):
        assert dashboard._interval == 1

    def test_not_running_initially(self, dashboard):
        assert dashboard._running is False


class TestDashboardKeyHandling:
    def test_q_stops_running(self, dashboard):
        dashboard._running = True
        result = dashboard._handle_key("q")
        assert dashboard._running is False
        assert result is True

    def test_Q_stops_running(self, dashboard):
        dashboard._running = True
        dashboard._handle_key("Q")
        assert dashboard._running is False

    def test_view_switch_1(self, dashboard):
        dashboard._handle_key("1")
        assert dashboard._view == View.ALL

    def test_view_switch_2(self, dashboard):
        dashboard._handle_key("2")
        assert dashboard._view == View.ORDERS

    def test_view_switch_3(self, dashboard):
        dashboard._handle_key("3")
        assert dashboard._view == View.INVENTORY

    def test_view_switch_4(self, dashboard):
        dashboard._handle_key("4")
        assert dashboard._view == View.PRODUCTION

    def test_enter_returns_true(self, dashboard):
        assert dashboard._handle_key("\r") is True
        assert dashboard._handle_key("\n") is True
        assert dashboard._handle_key(" ") is True

    def test_unknown_key_returns_false(self, dashboard):
        assert dashboard._handle_key("z") is False

    def test_view_switches_return_true(self, dashboard):
        for key in "1234":
            assert dashboard._handle_key(key) is True


class TestDashboardViews:
    def test_view_constants_defined(self):
        assert View.ALL        == "all"
        assert View.ORDERS     == "orders"
        assert View.INVENTORY  == "inventory"
        assert View.PRODUCTION == "production"


class TestDashboardRender:
    def test_render_calls_provider(self, dashboard, mock_provider):
        with patch("monitor.dashboard.clear_screen"):
            dashboard._render()
        mock_provider.get_snapshot.assert_called_once()

    def test_render_all_view_calls_provider(self, mock_provider, mock_snapshot):
        mock_provider.get_snapshot.return_value = mock_snapshot
        d = Dashboard(mock_provider, refresh_interval=1)
        d._view = View.ALL
        with patch("monitor.dashboard.clear_screen"):
            d._render()
        assert mock_provider.get_snapshot.call_count == 1

    @pytest.mark.parametrize("view", [View.ALL, View.ORDERS, View.INVENTORY, View.PRODUCTION])
    def test_render_does_not_raise(self, mock_provider, mock_snapshot, view):
        mock_provider.get_snapshot.return_value = mock_snapshot
        d = Dashboard(mock_provider, refresh_interval=1)
        d._view = view
        with patch("monitor.dashboard.clear_screen"):
            d._render()  # 예외가 발생하면 테스트 실패


class TestDashboardWithRealProvider:
    """실제 MockDataProvider 와 Dashboard 통합 테스트"""

    def test_render_with_real_data(self):
        provider = MockDataProvider()
        dashboard = Dashboard(provider, refresh_interval=1)
        with patch("monitor.dashboard.clear_screen"):
            dashboard._render()  # 예외 없이 완료되어야 함

    def test_view_transitions_do_not_raise(self):
        provider = MockDataProvider()
        dashboard = Dashboard(provider, refresh_interval=1)
        with patch("monitor.dashboard.clear_screen"):
            for view in (View.ALL, View.ORDERS, View.INVENTORY, View.PRODUCTION):
                dashboard._view = view
                dashboard._render()
