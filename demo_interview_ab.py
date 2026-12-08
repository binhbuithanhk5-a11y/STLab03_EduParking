"""Demo Bài 1: test không bao giờ đỏ / sai cách dùng pytest.raises (Interview 4.1 A, B)."""
from datetime import datetime
import pytest
from parking_app import ParkingLot, parking_fee

IN = datetime(2026, 3, 1, 8, 0)


def test_negative_unknown_vehicle_bad():          # A: PASS kể cả khi hàm KHÔNG ném lỗi
    try:
        parking_fee("CAR", 1)                     # cố tình gọi với dữ liệu HỢP LỆ -> không có lỗi
    except ValueError:
        assert True


def test_negative_unknown_vehicle_fixed():        # A: bản viết lại, sẽ FAIL nếu không có lỗi
    with pytest.raises(ValueError, match="INVALID_VEHICLE"):
        parking_fee("TRUCK", 1)


def test_negative_same_plate_bad():               # B: "59A-1111" sai định dạng -> NOT_ALLOWED ở lệnh 1
    lot = ParkingLot(2)
    with pytest.raises(ValueError):
        lot.check_in("59A-1111", "CAR", IN)
        lot.check_in("59A-1111", "CAR", IN)       # dòng này không bao giờ được chạy


def test_negative_same_plate_fixed():             # B: biển hợp lệ, Arrange ngoài raises, chỉ 1 Act trong raises
    lot = ParkingLot(2)
    lot.check_in("59A-11111", "CAR", IN)
    with pytest.raises(ValueError, match="ALREADY_INSIDE"):
        lot.check_in("59A-11111", "CAR", IN)
