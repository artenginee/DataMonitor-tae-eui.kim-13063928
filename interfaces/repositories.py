"""Controller 추상 인터페이스 — ISampleController, IOrderController, IProductionController"""
from abc import ABC, abstractmethod

from interfaces.models import Order, OrderStatus, ProductionJob, Sample


class ISampleController(ABC):
    """POC #1: interfaces/i_sample_controller.py"""

    @abstractmethod
    def add(self, name: str, avg_production_time: float,
            yield_rate: float, initial_inventory: int = 0) -> Sample: ...

    @abstractmethod
    def get_all(self) -> list[Sample]: ...

    @abstractmethod
    def get_by_id(self, sample_id: str) -> Sample | None: ...

    @abstractmethod
    def search_by_name(self, keyword: str) -> list[Sample]: ...

    @abstractmethod
    def update(self, sample_id: str, name: str,
               avg_production_time: float, yield_rate: float) -> bool: ...

    @abstractmethod
    def delete(self, sample_id: str) -> bool: ...

    @abstractmethod
    def add_inventory(self, sample_id: str, qty: int) -> bool: ...

    @abstractmethod
    def deduct_inventory(self, sample_id: str, qty: int) -> bool: ...


class IOrderController(ABC):
    """POC #1: interfaces/i_order_controller.py"""

    @abstractmethod
    def create(self, sample_id: str, customer_name: str, quantity: int) -> Order: ...

    @abstractmethod
    def get_all(self) -> list[Order]: ...

    @abstractmethod
    def get_by_id(self, order_id: str) -> Order | None: ...

    @abstractmethod
    def get_by_status(self, status: OrderStatus) -> list[Order]: ...

    @abstractmethod
    def update_status(self, order_id: str, new_status: OrderStatus) -> bool: ...


class IProductionController(ABC):
    """POC #1: interfaces/i_production_controller.py"""

    @abstractmethod
    def enqueue(self, order_id: str, sample_id: str, shortfall: int,
                yield_rate: float, avg_production_time: float) -> ProductionJob: ...

    @abstractmethod
    def get_current(self) -> ProductionJob | None: ...

    @abstractmethod
    def get_queued(self) -> list[ProductionJob]: ...

    @abstractmethod
    def complete_current(self) -> ProductionJob | None: ...
