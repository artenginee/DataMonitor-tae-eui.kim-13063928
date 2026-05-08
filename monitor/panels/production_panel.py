"""생산 라인 현황 패널 — Notion 스타일 (카드 레이아웃)"""
from interfaces.models import MonitorSnapshot, ProductionJob
from monitor.renderer import (
    Color, W, colorize, section_header,
    card_top, card_row, card_bottom, prop_row, progress_notion,
)

# 카드 안 prop 키 너비
_KW = 8


def _customer(snapshot: MonitorSnapshot, order_id: str) -> str:
    for orders in snapshot.orders_by_status.values():
        for o in orders:
            if o.order_id == order_id:
                return o.customer_name
    return "—"


def _sample_name(snapshot: MonitorSnapshot, sample_id: str) -> str:
    for info in snapshot.sample_stock_info:
        if info.sample.sample_id == sample_id:
            return info.sample.name
    return "—"


def _job_card(job: ProductionJob, snapshot: MonitorSnapshot) -> list[str]:
    """생산 중인 작업을 카드 형태로 렌더링합니다."""
    customer = _customer(snapshot, job.order_id)
    sname    = _sample_name(snapshot, job.sample_id)
    bar      = progress_notion(job.produced_qty, job.actual_production_qty)
    qty_info = (
        colorize(f"{job.produced_qty}", Color.TEXT + Color.BOLD)
        + colorize(f" / {job.actual_production_qty} 개", Color.MUTED)
    )
    pct = (job.produced_qty / job.actual_production_qty * 100
           if job.actual_production_qty > 0 else 0)

    title = (
        colorize("◉", Color.PURPLE)
        + "  "
        + colorize(job.job_id, Color.CYAN + Color.BOLD)
        + "  "
        + colorize(f"· 생산 진행 중  {pct:.0f}%", Color.MUTED)
    )

    rows = [
        card_top(),
        card_row(""),
        card_row(title),
        card_row(""),
        card_row(prop_row("주문", f"{job.order_id}  ·  {customer}", _KW)),
        card_row(prop_row("시료", f"{job.sample_id}  ·  {sname}",   _KW)),
        card_row(prop_row("목표량", f"{job.actual_production_qty} 개  ·  부족분 {job.shortfall} 개", _KW)),
        card_row(prop_row("예상시간", f"{job.total_production_time:.1f} h", _KW)),
        card_row(prop_row("투입시각", job.enqueued_at.strftime("%Y-%m-%d  %H:%M"), _KW)),
        card_row(""),
        card_row(prop_row("진행", f"{bar}  ·  {qty_info}", _KW)),
        card_row(""),
        card_bottom(),
    ]
    return rows


def render_production(snapshot: MonitorSnapshot) -> str:
    lines = [section_header("생산 라인")]

    # ── 현재 생산 중 ────────────────────────────────────────────────────────
    current = snapshot.current_production
    if current:
        lines.extend(_job_card(current, snapshot))
    else:
        lines.append("")
        lines.append(
            "  "
            + colorize("○", Color.GHOST)
            + "  "
            + colorize("현재 생산 중인 작업 없음", Color.MUTED)
        )

    # ── 생산 대기열 ─────────────────────────────────────────────────────────
    lines.append("")
    lines.append(
        "  "
        + colorize("생산 대기열  (FIFO)", Color.MUTED + Color.BOLD)
        + "  "
        + colorize("─" * (W - 22), Color.GHOST)
    )

    queue = snapshot.production_queue
    if queue:
        for i, job in enumerate(queue):
            sname = _sample_name(snapshot, job.sample_id)
            lines.append(
                f"    {colorize(str(i + 1), Color.MUTED)}   "
                + colorize("○", Color.GHOST)
                + "  "
                + colorize(job.job_id, Color.MUTED + Color.BOLD)
                + f"   {job.order_id}  ·  "
                + colorize(f"{job.sample_id}  {sname}", Color.MUTED)
                + f"   부족분 {job.shortfall} 개  ·  목표 {job.actual_production_qty} 개  ·  "
                + colorize(f"{job.total_production_time:.1f} h", Color.MUTED)
            )
    else:
        lines.append(
            "    " + colorize("대기 중인 생산 작업 없음", Color.GHOST)
        )

    return "\n".join(lines)
