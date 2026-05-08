"""pytest 공통 설정"""
import sys


def pytest_configure(config):
    """테스트 환경에서 stdout을 UTF-8로 설정합니다 (Windows cp949 인코딩 오류 방지)."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
