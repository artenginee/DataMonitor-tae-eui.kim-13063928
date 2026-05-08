"""
모니터링 대시보드 — Notion 스타일 레이아웃.
자동 갱신(N초) + 키 입력 뷰 전환 / 수동 갱신 지원.
"""
import time

from interfaces.data_provider import IMonitorDataProvider
from monitor.panels.inventory_panel import render_inventory
from monitor.panels.order_panel import render_order_list, render_order_summary
from monitor.panels.production_panel import render_production
from monitor.renderer import (
    Color, W,
    card_top, card_row, card_bottom,
    colorize, visible_len, ljust_v,
    clear_screen, make_separator,
)


class View:
    ALL        = "all"
    ORDERS     = "orders"
    INVENTORY  = "inventory"
    PRODUCTION = "production"


_VIEW_KR = {
    View.ALL:        "전체",
    View.ORDERS:     "주문",
    View.INVENTORY:  "재고",
    View.PRODUCTION: "생산",
}

_KEYMAP = {
    "1": View.ALL,
    "2": View.ORDERS,
    "3": View.INVENTORY,
    "4": View.PRODUCTION,
}


class Dashboard:
    DEFAULT_REFRESH = 5

    def __init__(
        self,
        provider: IMonitorDataProvider,
        refresh_interval: int = DEFAULT_REFRESH,
    ) -> None:
        self._provider = provider
        self._interval = refresh_interval
        self._view     = View.ALL
        self._running  = False

    # ── Public ────────────────────────────────────────────────────────────────

    def run(self) -> None:
        self._running = True
        try:
            while self._running:
                self._render()
                self._wait_for_input()
        except KeyboardInterrupt:
            pass
        finally:
            clear_screen()
            print(colorize("모니터링 도구를 종료합니다.", Color.MUTED))

    # ── Rendering ─────────────────────────────────────────────────────────────

    def _render(self) -> None:
        clear_screen()
        snapshot = self._provider.get_snapshot()

        # ── 헤더 카드 ──────────────────────────────────────────────────────
        ts         = snapshot.timestamp.strftime("%Y-%m-%d  %H:%M:%S")
        view_kr    = _VIEW_KR[self._view]
        view_badge = colorize(f"[ {view_kr} ]", Color.CYAN + Color.BOLD)

        # 첫 줄: 앱 이름 (왼) + 타임스탬프 (오)
        left1  = colorize("  반도체 생산 관리", Color.BOLD) + colorize("  ·  데이터 모니터링", Color.MUTED)
        right1 = colorize(ts, Color.MUTED)
        gap1   = W - 4 - visible_len(left1) - visible_len(right1)

        # 둘째 줄: 갱신 간격 (왼) + 현재 뷰 (오)
        left2  = colorize(f"  자동갱신  {self._interval}s", Color.GHOST)
        right2 = view_badge
        gap2   = W - 4 - visible_len(left2) - visible_len(right2)

        print(card_top())
        print(card_row(left1 + " " * max(gap1, 1) + right1))
        print(card_row(left2 + " " * max(gap2, 1) + right2))
        print(card_bottom())

        # ── 패널 ───────────────────────────────────────────────────────────
        if self._view in (View.ALL, View.ORDERS):
            print(render_order_summary(snapshot))
            print()

        if self._view in (View.ALL, View.INVENTORY):
            print(render_inventory(snapshot))
            print()

        if self._view in (View.ALL, View.PRODUCTION):
            print(render_production(snapshot))
            print()

        if self._view == View.ORDERS:
            print(render_order_list(snapshot))
            print()

        # ── 네비게이션 바 ──────────────────────────────────────────────────
        print(colorize("─" * W, Color.GHOST))
        nav = (
            colorize("  q", Color.CYAN) + colorize(" 종료", Color.MUTED)
            + "   "
            + colorize("1", Color.CYAN) + colorize(" 전체", Color.MUTED)
            + "   "
            + colorize("2", Color.CYAN) + colorize(" 주문", Color.MUTED)
            + "   "
            + colorize("3", Color.CYAN) + colorize(" 재고", Color.MUTED)
            + "   "
            + colorize("4", Color.CYAN) + colorize(" 생산", Color.MUTED)
            + "   "
            + colorize("↵", Color.CYAN) + colorize(" 새로고침", Color.MUTED)
        )
        print(nav)

    # ── Input ─────────────────────────────────────────────────────────────────

    def _wait_for_input(self) -> None:
        deadline = time.monotonic() + self._interval
        while time.monotonic() < deadline and self._running:
            if self._poll_key():
                break
            time.sleep(0.15)

    def _poll_key(self) -> bool:
        try:
            import msvcrt
            if not msvcrt.kbhit():
                return False
            key = msvcrt.getwch()
            if key in ("\x00", "\xe0"):
                msvcrt.getwch()
                return False
        except ImportError:
            import select, sys, tty, termios
            if not select.select([sys.stdin], [], [], 0)[0]:
                return False
            fd  = sys.stdin.fileno()
            old = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                key = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old)

        return self._handle_key(key)

    def _handle_key(self, key: str) -> bool:
        if key in ("q", "Q", "\x03"):
            self._running = False
            return True
        if key in _KEYMAP:
            self._view = _KEYMAP[key]
            return True
        if key in ("\r", "\n", " "):
            return True
        return False
