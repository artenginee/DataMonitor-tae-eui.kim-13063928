# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# 실행
python main.py                 # 기본 5초 자동갱신
python main.py --interval 3    # 갱신 간격 지정

# 전체 테스트
python -m pytest tests/

# 단일 테스트 파일
python -m pytest tests/test_renderer.py

# 단일 테스트
python -m pytest tests/test_renderer.py::TestMakeTable::test_box_borders

# 커버리지 포함 (HTML 리포트 → htmlcov/)
python -m pytest tests/ --cov=.
```

`pytest.ini`: `pythonpath = .`, `addopts = -s --cov-report=html`  
외부 의존성 없음 — 표준 라이브러리 + pytest + pytest-cov만 사용.

## 아키텍처

데이터 흐름: `IMonitorDataProvider` → `MonitorSnapshot` → 각 패널 → `Dashboard` 출력

```
interfaces/         공통 계약 (외부 의존 없음)
  models.py           도메인 모델: Sample, Order, ProductionJob, MonitorSnapshot 등
  repositories.py     Controller 인터페이스: ISampleController, IOrderController, IProductionController
  data_provider.py    IMonitorDataProvider — get_snapshot() 단일 메서드

adapters/
  mock_adapter.py     IMonitorDataProvider 구현체 (더미 데이터, 생산 진행 시뮬레이션)

monitor/
  renderer.py         렌더링 유틸리티 (아래 참고)
  dashboard.py        Dashboard 클래스 — 루프·키 입력·뷰 전환 담당
  panels/
    order_panel.py      render_order_summary(), render_order_list()
    inventory_panel.py  render_inventory()
    production_panel.py render_production()
```

### renderer.py 두 가지 API

패널 코드에서 사용하는 **Notion 스타일 API**:
- `section_header(title)` — `  Title  ─────────` 형태 섹션 구분
- `card_top/card_row/card_bottom` — `╭─╮ │ │ ╰─╯` 카드 레이아웃
- `notion_table(headers, rows, col_widths)` — 테두리 없는 테이블
- `status_badge(status)` / `stock_badge(stock)` — `[ ● LABEL ]` 배경색·테두리 배지
- `progress_notion(current, total)` — `████░░░░  75.0%`
- `prop_row(key, value, key_w)` — `key  ·  value` Property 행

테스트에서 직접 검증하는 **하위 호환 API** (변경 금지):
`make_header`, `make_subheader`, `make_separator`, `make_table`, `progress_bar`, `status_color`

### ANSI 정렬 규칙

`visible_len(s)` — ANSI 코드를 제거한 실제 표시 길이.  
`ljust_v(s, w)` — `visible_len` 기준 패딩. 컬러 셀이 포함된 테이블·배지 정렬에 반드시 사용.  
`len()` 대신 `visible_len()`, `str.ljust()` 대신 `ljust_v()` 를 써야 열이 맞는다.

### 배지 색상 추가·변경

`renderer.py`의 `_STATUS_META` / `_STOCK_META` 딕셔너리만 수정:

```python
_STATUS_META = {
    "STATUS_NAME": ("도트문자", "fg_코드", "bg_코드"),
    # fg: ANSI 전경색 코드 (31-36), bg: bright 배경 코드 (101-106)
}
```

### 뷰 전환

`Dashboard._view` 를 `View.ALL / ORDERS / INVENTORY / PRODUCTION` 으로 설정.  
`_render()` 가 뷰에 따라 패널 조합을 결정. `ALL` 뷰는 요약만, `ORDERS` 뷰는 요약+상세 목록 모두 출력.

### 테스트 주의사항

`tests/conftest.py` 에서 `sys.stdout.reconfigure(encoding="utf-8")` 를 전역 적용 (Windows cp949 인코딩 오류 방지).  
`Dashboard._render()` 테스트 시 `patch("monitor.dashboard.clear_screen")` 필수.
