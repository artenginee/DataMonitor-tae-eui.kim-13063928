"""
Notion 스타일 콘솔 렌더링 유틸리티.

Notion 스타일 (패널 사용):
  section_header, card_top, card_row, card_bottom,
  status_badge, stock_badge, prop_row, progress_notion, notion_table

기존 API (하위 호환 / 테스트 유지):
  make_header, make_subheader, make_separator, make_table,
  progress_bar, status_color
"""
import os
import platform
import re

W = SCREEN_WIDTH = 80   # 터미널 너비

# ── ANSI 팔레트 (Notion 무채색 계열) ──────────────────────────────────────────

class Color:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"

    TEXT   = "\033[97m"   # 기본 텍스트
    MUTED  = "\033[37m"   # 보조 텍스트
    GRAY   = GHOST = "\033[90m"   # 테두리 / 희미한 텍스트

    # 상태 색상 — 표준 밝기(muted)
    AMBER  = "\033[33m"   # RESERVED · 부족
    PURPLE = "\033[35m"   # PRODUCING
    GREEN  = "\033[32m"   # CONFIRMED · 여유
    BLUE   = "\033[34m"   # RELEASE
    RED    = "\033[31m"   # 고갈

    CYAN   = "\033[36m"   # 강조

    # Bright variants — 하위 호환용
    RED2     = "\033[91m"
    GREEN2   = "\033[92m"
    YELLOW2  = "\033[93m"
    BLUE2    = "\033[94m"
    MAGENTA2 = "\033[95m"
    CYAN2    = "\033[96m"
    WHITE    = "\033[97m"
    MAGENTA  = "\033[95m"
    YELLOW   = "\033[93m"


# ── 기본 유틸 ──────────────────────────────────────────────────────────────────

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def enable_ansi() -> None:
    """Windows 10+ 에서 ANSI 이스케이프를 활성화합니다."""
    if platform.system() == "Windows":
        os.system("")


def colorize(text: str, color: str) -> str:
    return f"{color}{text}{Color.RESET}"


def visible_len(s: str) -> int:
    return len(_ANSI_RE.sub("", s))


def ljust_v(s: str, w: int, fill: str = " ") -> str:
    """ANSI 코드를 고려한 left-justify."""
    return s + fill * max(0, w - visible_len(s))


def clear_screen() -> None:
    os.system("cls" if platform.system() == "Windows" else "clear")


# ── 상태 배지 (Notion 태그 스타일: 테두리 + 배경색) ────────────────────────────
#
#  렌더 결과 예시:
#    [33m[[103;30m ● RESERVED [0m[33m][0m
#    ─ 테두리 : 전경색 [ ] (상태별 색상)
#    ─ 배경색 : bright ANSI 배경 + 어두운 텍스트 (30m)
#
#  _STATUS_META  : (도트, fg 코드, bg 코드)
#  _STOCK_META   : (도트, fg 코드, bg 코드)

_STATUS_META: dict = {
    "RESERVED":  ("●", "33",  "103"),  # amber  border / bright-yellow  bg
    "PRODUCING": ("◉", "35",  "105"),  # purple border / bright-magenta bg
    "CONFIRMED": ("✓", "32",  "102"),  # green  border / bright-green   bg
    "RELEASE":   ("→", "34",  "104"),  # blue   border / bright-blue    bg
    "REJECTED":  ("✗", "31",  "101"),  # red    border / bright-red     bg
}

_STOCK_META: dict = {
    "여유": ("●", "32", "102"),  # green  border / bright-green  bg
    "부족": ("◐", "33", "103"),  # amber  border / bright-yellow bg
    "고갈": ("○", "31", "101"),  # red    border / bright-red    bg
}

_DEFAULT_BADGE = ("●", "37", "47")


def _make_badge(dot: str, label: str, fg: str, bg: str) -> str:
    """[ ● LABEL ] 형태의 배지 (테두리 fg 색상, 내부 bg 배경 + 어두운 텍스트)."""
    border = f"\033[{fg}m"
    fill   = f"\033[{bg};30m"
    rst    = Color.RESET
    return f"{border}[{fill} {dot} {label} {rst}{border}]{rst}"


def status_badge(status: str) -> str:
    """[ ● RESERVED ]  (테두리 + 배경색 배지)"""
    dot, fg, bg = _STATUS_META.get(status, _DEFAULT_BADGE)
    return _make_badge(dot, status, fg, bg)


def stock_badge(stock: str) -> str:
    """[ ● 여유 ] / [ ◐ 부족 ] / [ ○ 고갈 ]"""
    dot, fg, bg = _STOCK_META.get(stock, _DEFAULT_BADGE)
    return _make_badge(dot, stock, fg, bg)


def _status_bar_color(status: str) -> str:
    """미니 바 전경색 반환 (fg 코드 → ANSI 이스케이프 문자열)."""
    _, fg, _ = _STATUS_META.get(status, _DEFAULT_BADGE)
    return f"\033[{fg}m"


# ── Notion 스타일 레이아웃 요소 ────────────────────────────────────────────────

def section_header(title: str, width: int = W) -> str:
    """
      Title  ─────────────────────────────────────────────────
    """
    inner = f"  {title}  "
    line  = "─" * (width - len(inner))
    return "\n" + colorize(inner, Color.BOLD) + colorize(line, Color.GHOST)


def card_top(width: int = W) -> str:
    return colorize("╭" + "─" * (width - 2) + "╮", Color.GHOST)


def card_bottom(width: int = W) -> str:
    return colorize("╰" + "─" * (width - 2) + "╯", Color.GHOST)


def card_row(content: str, width: int = W) -> str:
    """│  content …padding…  │"""
    inner_w = width - 4
    padded  = ljust_v("  " + content, inner_w)
    return colorize("│", Color.GHOST) + padded + colorize("  │", Color.GHOST)


def prop_row(key: str, value: str, key_w: int = 10, indent: int = 0) -> str:
    """key (muted, fixed width)  ·  value"""
    k = ljust_v(colorize(key, Color.MUTED), key_w + len(Color.MUTED) + len(Color.RESET))
    return " " * indent + k + colorize("  ·  ", Color.GHOST) + value


def progress_notion(current: int, total: int, width: int = 26) -> str:
    """████████░░░░  75.0%"""
    if total <= 0:
        return colorize("░" * width, Color.GHOST) + "    0%"
    pct    = min(current / total, 1.0)
    filled = int(pct * width)
    color  = Color.GREEN if pct >= 0.7 else (Color.AMBER if pct >= 0.3 else Color.RED)
    bar    = colorize("█" * filled, color) + colorize("░" * (width - filled), Color.GHOST)
    return bar + f"  {pct * 100:5.1f}%"


def mini_count_bar(count: int, total: int, color: str, width: int = 22) -> str:
    """상태별 비율 미니 바 + 백분율"""
    if total <= 0:
        return colorize("░" * width, Color.GHOST) + "    0%"
    pct    = count / total
    filled = int(pct * width)
    bar    = colorize("█" * filled, color) + colorize("░" * (width - filled), Color.GHOST)
    return bar + f"  {pct * 100:4.0f}%"


def notion_table(
    headers: list[str],
    rows: list[list],
    col_widths: list[int],
    indent: int = 4,
) -> str:
    """
    Notion 스타일 테이블 (테두리 없음, 헤더 밑줄만).
    색상 포함 셀도 visible_len 기준 정렬 보장.
    """
    pad = " " * indent

    def fmt_cell(item: str, w: int) -> str:
        s    = str(item)
        vlen = visible_len(s)
        if vlen <= w - 1:
            return s + " " * (w - vlen)
        return s

    header_cells = [
        colorize(ljust_v(h, w), Color.MUTED + Color.BOLD)
        for h, w in zip(headers, col_widths)
    ]
    header = pad + ("   ".join(header_cells))

    sep_w = sum(col_widths) + 3 * (len(col_widths) - 1)
    sep   = pad + colorize("─" * sep_w, Color.GHOST)

    lines = [header, sep]
    for row in rows:
        cells = [fmt_cell(str(c), w) for c, w in zip(row, col_widths)]
        lines.append(pad + "   ".join(cells))

    return "\n".join(lines)


# ── 하위 호환 API (test 에서 직접 사용) ───────────────────────────────────────

def make_header(title: str, width: int = W) -> str:
    padding = (width - len(title) - 2) // 2
    left    = "═" * padding
    right   = "═" * (width - padding - len(title) - 2)
    return colorize(f"{left} {title} {right}", Color.CYAN + Color.BOLD)


def make_subheader(title: str, width: int = W) -> str:
    inner = f" {title} "
    right = width - 2 - len(inner)
    return colorize("──" + inner + "─" * right, Color.BLUE)


def make_separator(width: int = W, char: str = "─") -> str:
    return colorize(char * width, Color.GRAY)


def make_table(
    headers: list[str],
    rows: list[list],
    col_widths: list[int],
) -> str:
    """박스-드로잉 테이블 (하위 호환용, 테스트에서 직접 검증)."""
    top    = "┌" + "┬".join("─" * w for w in col_widths) + "┐"
    h_sep  = "├" + "┼".join("─" * w for w in col_widths) + "┤"
    bottom = "└" + "┴".join("─" * w for w in col_widths) + "┘"

    def fmt_row(items: list, bold: bool = False) -> str:
        cells = []
        for item, w in zip(items, col_widths):
            s    = str(item)
            vlen = visible_len(s)
            if vlen <= w - 2:
                cell = " " + s + " " * (w - vlen - 1)
            elif vlen <= w - 1:
                cell = " " + s
            else:
                cell = s[:w]
            if bold:
                cell = colorize(cell, Color.BOLD)
            cells.append(cell)
        return "│" + "│".join(cells) + "│"

    lines = [
        colorize(top,   Color.GRAY),
        fmt_row(headers, bold=True),
        colorize(h_sep, Color.GRAY),
    ]
    for row in rows:
        lines.append(fmt_row(row))
    lines.append(colorize(bottom, Color.GRAY))
    return "\n".join(lines)


def progress_bar(current: int, total: int, width: int = 22) -> str:
    """하위 호환용 진행 바."""
    if total <= 0:
        return colorize("[" + "░" * width + "]", Color.GRAY) + "   0%"
    pct    = min(current / total, 1.0)
    filled = int(pct * width)
    color  = Color.GREEN if pct >= 0.7 else (Color.AMBER if pct >= 0.3 else Color.RED)
    bar    = colorize("█" * filled + "░" * (width - filled), color)
    return f"[{bar}]  {pct * 100:5.1f}%"


def status_color(text: str) -> str:
    """하위 호환용 상태 색상."""
    _m = {
        "RESERVED":  Color.AMBER,
        "REJECTED":  Color.RED,
        "PRODUCING": Color.PURPLE,
        "CONFIRMED": Color.GREEN,
        "RELEASE":   Color.BLUE,
        "여유":       Color.GREEN,
        "부족":       Color.AMBER,
        "고갈":       Color.RED,
    }
    return colorize(text, _m.get(text, Color.MUTED))
