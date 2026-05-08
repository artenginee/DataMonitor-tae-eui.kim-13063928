# DataMonitor — POC #3 데이터 모니터링 Tool

반도체 주문/생산 관리 시스템의 현재 상태를 콘솔에서 실시간으로 조회하는 관리자 도구입니다.

---

## 목적

데이터 조작 없이 시스템 전체 상태를 **읽기 전용**으로 실시간 표시합니다.

| 뷰 | 표시 내용 |
|---|---|
| **주문** | 상태별 건수 및 주문 목록 |
| **재고** | 시료별 재고량과 주문 대비 상태 |
| **생산** | 현재 작업 진행률과 대기열 |

---

## 실행

```bash
python main.py               # 5초 자동갱신 (기본값)
python main.py --interval 3  # 갱신 간격 직접 지정 (초)
```

### 키 조작

| 키 | 동작 |
|---|---|
| `1` | 전체 뷰 |
| `2` | 주문 뷰 |
| `3` | 재고 뷰 |
| `4` | 생산 뷰 |
| `Enter` / `Space` | 즉시 새로고침 |
| `q` / `Ctrl-C` | 종료 |

---

## 설계 구조

```
interfaces/
  data_provider.py     IMonitorDataProvider — get_snapshot() 단일 메서드
  models.py            MonitorSnapshot 및 하위 데이터 모델

adapters/
  mock_adapter.py      독립 실행용 더미 데이터 구현체

monitor/
  dashboard.py         이벤트 루프 · 키 입력 · 뷰 전환
  renderer.py          ANSI 렌더링 유틸리티 (Notion 스타일)
  panels/              뷰별 렌더 함수 (MonitorSnapshot → str)
```

**`IMonitorDataProvider` 단일 의존**  
`Dashboard`는 `get_snapshot() → MonitorSnapshot` 하나만 호출합니다. 데이터 출처와 표시 로직이 완전히 분리되어 있어 `MockDataProvider`를 실제 구현체로 교체해도 `monitor/` 코드는 변경이 없습니다.

**`MonitorSnapshot` 단일 시점 집계**  
한 번의 `get_snapshot()` 호출 결과를 모든 패널이 공유합니다. 화면 내 데이터가 항상 동일한 시점을 기준으로 표시됩니다.

---

## 테스트

```bash
python -m pytest tests/                            # 전체 (100개)
python -m pytest tests/test_panels.py              # 패널 렌더링
python -m pytest tests/test_renderer.py            # 렌더링 유틸
python -m pytest tests/ --cov=. --cov-report=html  # 커버리지 (htmlcov/)
```

| 테스트 파일 | 검증 대상 |
|---|---|
| `test_renderer.py` | `visible_len`, 테이블 정렬, 배지, 진행 바 |
| `test_panels.py` | 각 패널 출력에 필수 문자열 포함 여부 |
| `test_dashboard.py` | 키 처리 · 뷰 전환 · 렌더 예외 없음 |
| `test_mock_adapter.py` | 스냅샷 생성 및 생산 시뮬레이션 진행 |
| `test_models.py` | 데이터 모델 생성 · 기본값 |
