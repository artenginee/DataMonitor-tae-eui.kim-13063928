"""시료별 재고 현황 패널 — Notion 스타일"""
from interfaces.models import MonitorSnapshot, StockStatus
from monitor.renderer import (
    Color, colorize, section_header, stock_badge, notion_table,
)


def render_inventory(snapshot: MonitorSnapshot) -> str:
    """시료별 재고 / 주문량 / 부족분 / 상태 표시."""
    lines = [section_header("시료별 재고")]

    rows = []
    for info in snapshot.sample_stock_info:
        s        = info.sample
        shortage = max(0, info.total_ordered - s.inventory)

        # 시료 셀: ID + 이름
        sample_cell = (
            colorize(s.sample_id, Color.CYAN)
            + "  "
            + colorize(s.name, Color.MUTED)
        )

        # 부족분 셀: 양수면 빨간색, 0이면 희미하게
        if shortage > 0:
            shortage_cell = colorize(f"{shortage:>4} 개", Color.RED)
        else:
            shortage_cell = colorize(f"{shortage:>4} 개", Color.GHOST)

        rows.append([
            sample_cell,
            f"{s.inventory:>5} 개",
            f"{info.total_ordered:>5} 개",
            shortage_cell,
            stock_badge(info.stock_status.value),
        ])

    lines.append(notion_table(
        ["시료", "재고", "주문량", "부족분", "상태"],
        rows,
        [26, 8, 8, 8, 12],
    ))

    legend = (
        f"    {colorize('범례', Color.MUTED)}   "
        f"{stock_badge('여유')}  재고 ≥ 주문   "
        f"{stock_badge('부족')}  재고 < 주문   "
        f"{stock_badge('고갈')}  재고 = 0"
    )
    lines.append(f"\n{legend}")
    return "\n".join(lines)
