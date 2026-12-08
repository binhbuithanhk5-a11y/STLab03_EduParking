"""Demo Interview 4.1 C, D."""
from datetime import datetime
import pytest
from parking_app import ParkingLot, parking_fee

IN = datetime(2026, 3, 1, 8, 0)


def test_fee_bad():                                # C: expected chép lại công thức của code
    hours = 6
    expected = 5_000 + max(0, hours - 4) * 2_000
    assert parking_fee("MOTORBIKE", hours) == expected


@pytest.mark.parametrize("hours, expected", [(6, 9_000)])   # C: expected tính tay từ requirement
def test_fee_fixed(hours, expected):
    assert parking_fee("MOTORBIKE", hours) == expected      # 5.000 + 2 giờ x 2.000


class TestLotBad:                                  # D: lot là thuộc tính LỚP -> dùng chung
    lot = ParkingLot(1)

    def test_positive_check_in(self):
        self.lot.check_in("59A-11111", "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_lot_starts_empty(self):
        assert self.lot.occupied == 0


class TestLotFixed:                                # D: setup_method tạo lot mới cho từng test
    def setup_method(self):
        self.lot = ParkingLot(1)

    def test_positive_check_in(self):
        self.lot.check_in("59A-11111", "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_lot_starts_empty(self):
        assert self.lot.occupied == 0
