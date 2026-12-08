"""Demo Bài 3.4: test phụ thuộc thứ tự (state dùng chung ở mức module)."""
from datetime import datetime
from parking_app import ParkingLot

lot = ParkingLot(1)                       # dùng chung -> test phụ thuộc thứ tự


def test_positive_a_check_in_fills_lot():
    lot.check_in("59A-11111", "CAR", datetime(2026, 3, 1, 8, 0))
    assert lot.occupied == 1


def test_positive_b_new_lot_is_empty():
    assert lot.occupied == 0
