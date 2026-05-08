"""주문 현황 패널 — Notion 스타일"""
from interfaces.models import MonitorSnapshot, OrderStatus
from monitor.renderer import (
    Color, colorize, ljust_v, section_header,
    status_badge, mini_count_bar, notion_table, _status_bar_color,
)

ACTIVE_STATUSES = [
    OrderStatus.RESERVED,
    OrderStatus.PRODUCING,
    OrderStatus.CONFIRMED,
    OrderStatus.RELEASE,
]


def render_order_summary(snapshot: MonitorSnapshot) -> str:
    """상태별 주문 건수 + 비율 미니 바."""
    lines = [section_header("주문 현황")]

    total = sum(snapshot.order_counts.get(s, 0) for s in ACTIVE_STATUSES)

    # 배지 최대 visible_len([ ◉ PRODUCING ]) = 15 → 18 로 통일
    BADGE_W = 18
    # 건수 필드 : "99건" 기준 visible 4 → 5 로 통일
    CNT_W   = 5

    for status in ACTIVE_STATUSES:
        count = snapshot.order_counts.get(status, 0)
        badge = ljust_v(status_badge(status.value), BADGE_W)
        cnt   = ljust_v(colorize(f"{count}건", Color.TEXT + Color.BOLD), CNT_W)
        bar   = mini_count_bar(count, total, _status_bar_color(status.value))
        lines.append(f"    {badge}   {cnt}   {bar}")

    lines.append(f"\n    {colorize('─' * 20, Color.GHOST)}")
    lines.append(
        f"    {ljust_v(colorize('총', Color.MUTED), BADGE_W)}"
        f"   {colorize(str(total) + '건', Color.BOLD)}"
    )
    return "\n".join(lines)


def render_order_list(snapshot: MonitorSnapshot) -> str:
    """유효 상태별 주문 상세 목록."""
    lines = [section_header("주문 상세")]

    any_order = False
    for status in ACTIVE_STATUSES:
        orders = snapshot.orders_by_status.get(status, [])
        if not orders:
            continue
        any_order = True

        badge = status_badge(status.value)
        cnt   = colorize(f"({len(orders)}건)", Color.MUTED)
        lines.append(f"\n  {badge}  {cnt}")

        rows = [
            [
                colorize(o.order_id, Color.CYAN),
                o.customer_name,
                f"{o.quantity:>5} 개",
                colorize(o.created_at.strftime("%m/%d  %H:%M"), Color.MUTED),
            ]
            for o in orders
        ]
        lines.append(notion_table(
            ["주문 ID", "고객명", "수량", "접수일시"],
            rows,
            [9, 16, 8, 12],
        ))

    if not any_order:
        lines.append(f"\n    {colorize('표시할 주문이 없습니다.', Color.GRAY)}")

    return "\n".join(lines)
