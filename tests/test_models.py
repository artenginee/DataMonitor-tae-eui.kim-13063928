"""interfaces/models.py 도메인 모델 단위 테스트"""
import pytest
from datetime import datetime

from interfaces.models import (
    Order, OrderStatus, ProductionJob, Sample, StockStatus,
    SampleStockInfo, MonitorSnapshot,
)


class TestOrderStatus:
    def test_all_statuses_exist(self):
        values = {s.value for s in OrderStatus}
        assert values == {"RESERVED", "REJECTED", "PRODUCING", "CONFIRMED", "RELEASE"}

    def test_enum_identity(self):
        assert OrderStatus("RESERVED") is OrderStatus.RESERVED


class TestStockStatus:
    def test_korean_values(self):
        assert StockStatus.SURPLUS.value  == "여유"
        assert StockStatus.SHORT.value    == "부족"
        assert StockStatus.DEPLETED.value == "고갈"


class TestSample:
    def test_default_inventory(self):
        s = Sample(sample_id="S001", name="웨이퍼", avg_production_time=0.25,
                   yield_rate=0.85)
        assert s.inventory == 0

    def test_with_inventory(self):
        s = Sample("S002", "GaAs", 0.5, 0.80, inventory=100)
        assert s.inventory == 100
        assert s.yield_rate == 0.80

    def test_fields(self):
        s = Sample("S003", "GaN", 0.3, 0.90, 50)
        assert s.sample_id == "S003"
        assert s.name == "GaN"
        assert s.avg_production_time == 0.3


class TestOrder:
    def test_default_status(self):
        o = Order(order_id="O001", sample_id="S001",
                  customer_name="삼성", quantity=10)
        assert o.status is OrderStatus.RESERVED

    def test_created_at_auto(self):
        before = datetime.now()
        o = Order("O002", "S001", "LG", 5)
        after = datetime.now()
        assert before <= o.created_at <= after

    def test_custom_status(self):
        o = Order("O003", "S002", "SK", 20, status=OrderStatus.CONFIRMED)
        assert o.status is OrderStatus.CONFIRMED


class TestProductionJob:
    def test_defaults(self):
        job = ProductionJob(
            job_id="J001", order_id="O001", sample_id="S001",
            shortfall=10, actual_production_qty=12,
            total_production_time=5.04,
        )
        assert job.produced_qty == 0
        assert job.is_in_progress is False

    def test_in_progress(self):
        job = ProductionJob(
            job_id="J002", order_id="O002", sample_id="S002",
            shortfall=5, actual_production_qty=6,
            total_production_time=2.5,
            produced_qty=3, is_in_progress=True,
        )
        assert job.produced_qty == 3
        assert job.is_in_progress is True

    def test_enqueued_at_auto(self):
        before = datetime.now()
        job = ProductionJob("J003", "O003", "S003", 0, 0, 0.0)
        after = datetime.now()
        assert before <= job.enqueued_at <= after


class TestSampleStockInfo:
    def test_surplus(self):
        s = Sample("S001", "웨이퍼", 0.25, 0.85, inventory=100)
        info = SampleStockInfo(sample=s, total_ordered=50, stock_status=StockStatus.SURPLUS)
        assert info.stock_status is StockStatus.SURPLUS

    def test_depleted(self):
        s = Sample("S002", "GaAs", 0.5, 0.80, inventory=0)
        info = SampleStockInfo(sample=s, total_ordered=30, stock_status=StockStatus.DEPLETED)
        assert info.sample.inventory == 0
