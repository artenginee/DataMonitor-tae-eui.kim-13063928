"""monitor/renderer.py 렌더링 유틸리티 단위 테스트"""
import pytest
import re

from monitor.renderer import (
    Color, colorize, visible_len, ljust_v, make_header, make_separator,
    make_subheader, make_table, progress_bar, status_color,
)

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def strip_ansi(s: str) -> str:
    return _ANSI_RE.sub("", s)


# ── visible_len / ljust_v ────────────────────────────────────────────────────

class TestVisibleLen:
    def test_plain_text(self):
        assert visible_len("hello") == 5

    def test_ansi_colored(self):
        colored = colorize("hello", Color.RED)
        assert visible_len(colored) == 5

    def test_empty(self):
        assert visible_len("") == 0

    def test_multi_color(self):
        s = colorize("AB", Color.GREEN) + colorize("CD", Color.BLUE)
        assert visible_len(s) == 4


class TestLjustV:
    def test_pads_plain_text(self):
        result = ljust_v("hi", 10)
        assert len(result) == 10

    def test_pads_colored_text(self):
        colored = colorize("hi", Color.CYAN)
        result = ljust_v(colored, 10)
        assert visible_len(result) == 10

    def test_no_pad_when_exact(self):
        colored = colorize("hello", Color.RED)
        result = ljust_v(colored, 5)
        assert visible_len(result) == 5


# ── progress_bar ─────────────────────────────────────────────────────────────

class TestProgressBar:
    def test_empty_bar(self):
        bar = strip_ansi(progress_bar(0, 10))
        assert "0%" in bar
        assert "░" in bar

    def test_full_bar(self):
        bar = strip_ansi(progress_bar(10, 10))
        assert "100" in bar
        assert "█" in bar

    def test_half_bar(self):
        bar = strip_ansi(progress_bar(5, 10))
        assert "50" in bar

    def test_zero_total(self):
        bar = strip_ansi(progress_bar(0, 0))
        assert "0%" in bar

    def test_exceeds_total_clipped(self):
        bar = strip_ansi(progress_bar(15, 10))
        assert "100" in bar


# ── status_color ─────────────────────────────────────────────────────────────

class TestStatusColor:
    def test_known_statuses_are_colored(self):
        for s in ("RESERVED", "REJECTED", "PRODUCING", "CONFIRMED", "RELEASE",
                  "여유", "부족", "고갈"):
            result = status_color(s)
            assert strip_ansi(result) == s
            assert "\033[" in result  # ANSI 코드 포함 확인

    def test_unknown_status_passthrough(self):
        result = status_color("UNKNOWN")
        assert strip_ansi(result) == "UNKNOWN"


# ── make_table ───────────────────────────────────────────────────────────────

class TestMakeTable:
    def test_contains_headers(self):
        table = strip_ansi(make_table(["ID", "Name"], [["A1", "Alice"]], [6, 10]))
        assert "ID" in table
        assert "Name" in table

    def test_contains_data(self):
        table = strip_ansi(make_table(["ID", "Val"], [["X1", "100"]], [6, 6]))
        assert "X1" in table
        assert "100" in table

    def test_box_borders(self):
        table = make_table(["H"], [["R"]], [6])
        assert "┌" in table
        assert "└" in table
        assert "│" in table

    def test_multiple_rows(self):
        rows = [["R1", "V1"], ["R2", "V2"], ["R3", "V3"]]
        table = strip_ansi(make_table(["ID", "Val"], rows, [5, 5]))
        assert "R1" in table
        assert "R2" in table
        assert "R3" in table

    def test_colored_cell_alignment(self):
        """색상이 있는 셀이 포함된 테이블도 박스 구조가 깨지지 않아야 합니다."""
        colored_val = status_color("RESERVED")
        table = make_table(["Status"], [[colored_val]], [12])
        lines = table.split("\n")
        # 모든 행의 │ 위치가 일치해야 함
        visible_lines = [strip_ansi(l) for l in lines]
        widths = {len(l) for l in visible_lines if l.strip()}
        assert len(widths) == 1, f"줄 폭이 불일치: {widths}"


# ── make_header / make_separator / make_subheader ────────────────────────────

class TestLayoutElements:
    def test_header_contains_title(self):
        h = strip_ansi(make_header("테스트 헤더"))
        assert "테스트 헤더" in h

    def test_subheader_contains_title(self):
        s = strip_ansi(make_subheader("서브헤더"))
        assert "서브헤더" in s

    def test_separator_is_single_line(self):
        sep = strip_ansi(make_separator())
        assert "\n" not in sep
        assert len(sep) > 0
