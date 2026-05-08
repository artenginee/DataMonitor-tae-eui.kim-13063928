"""
POC #3 — 데이터 모니터링 Tool
반도체 주문/생산 관리 시스템의 현재 데이터 상태를 콘솔에서 실시간 조회합니다.

실행:
    python main.py                  # 기본 5초 자동갱신
    python main.py --interval 10    # 10초 자동갱신
"""
import argparse

from adapters.mock_adapter import MockDataProvider
from monitor.dashboard import Dashboard
from monitor.renderer import enable_ansi


def main() -> None:
    parser = argparse.ArgumentParser(
        description="반도체 생산 관리 시스템 — 데이터 모니터링 도구 (POC #3)"
    )
    parser.add_argument(
        "--interval", "-i",
        type=int, default=5,
        metavar="SEC",
        help="자동 갱신 간격(초). 기본값: 5",
    )
    args = parser.parse_args()

    enable_ansi()

    provider = MockDataProvider()

    dashboard = Dashboard(provider, refresh_interval=args.interval)
    dashboard.run()


if __name__ == "__main__":
    main()
