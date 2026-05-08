"""모니터링 대시보드용 데이터 제공 인터페이스"""
from abc import ABC, abstractmethod

from interfaces.models import MonitorSnapshot


class IMonitorDataProvider(ABC):
    @abstractmethod
    def get_snapshot(self) -> MonitorSnapshot:
        """현재 시스템 전체 상태의 스냅샷을 반환합니다."""
        ...
