"""Unit test cho PHẦN A (REQ-01 đến REQ-05): các hàm thuần của EduParking.

Expected luôn được suy ra từ requirement (ghi chú ngay cạnh dữ liệu), không lấy từ output của ứng dụng.
"""
from datetime import datetime, timedelta

import pytest

from parking_app import is_valid_plate, occupancy_rate, parked_hours, parking_fee

TIME_IN = datetime(2026, 3, 1, 8, 0)


class TestReq01Plate:
    def test_positive_standard_plate_is_valid(self):
        assert is_valid_plate("59A-12345")

    @pytest.mark.parametrize("plate", [
        "",                # rỗng
        "59a-12345",       # chữ thường
        "5A-12345",        # chỉ 1 số đầu
        "599A-12345",      # 3 số đầu
        "59A12345",        # thiếu gạch nối
        "59A-1234",        # chỉ 4 số cuối
        "59A-123456",      # 6 số cuối
        "AA-12345",        # thiếu số đầu
        "59A-1234X",       # có chữ ở phần số cuối
        "59A-12345\n",     # ký tự thừa ở cuối
    ])
    def test_negative_wrong_format_is_invalid(self, plate):
        assert not is_valid_plate(plate)

    @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
    def test_edge_smallest_and_largest_plate_are_valid(self, plate):
        assert is_valid_plate(plate)


class TestReq02ParkedHours:
    @pytest.mark.parametrize("minutes, expected", [
        (90, 2),     # 1h30 -> làm tròn lên 2 giờ
        (150, 3),    # 2h30 -> 3 giờ
        (600, 10),   # đúng 10 giờ -> 10
    ])
    def test_positive_hours_are_rounded_up(self, minutes, expected):
        time_out = TIME_IN + timedelta(minutes=minutes)           # Arrange
        hours = parked_hours(TIME_IN, time_out)                   # Act
        assert hours == expected                                  # Assert

    def test_negative_time_out_before_time_in_raises(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(TIME_IN, TIME_IN - timedelta(minutes=1))

    @pytest.mark.parametrize("minutes, expected", [
        (0, 1),      # vào và ra cùng lúc: tối thiểu 1 giờ
        (1, 1),
        (59, 1),
        (60, 1),     # ĐÚNG 60 phút tính 1 giờ
        (61, 2),     # quá 60 phút 1 phút -> 2 giờ
        (120, 2),
        (121, 3),
    ])
    def test_edge_minutes_around_hour_boundary(self, minutes, expected):
        assert parked_hours(TIME_IN, TIME_IN + timedelta(minutes=minutes)) == expected

    def test_edge_one_second_over_an_hour_counts_two_hours(self):
        assert parked_hours(TIME_IN, TIME_IN + timedelta(hours=1, seconds=1)) == 2

    def test_edge_stay_across_midnight(self):
        late = datetime(2026, 3, 1, 23, 30)
        assert parked_hours(late, datetime(2026, 3, 2, 0, 30)) == 1


class TestReq03MotorbikeFee:
    @pytest.mark.parametrize("hours, expected", [
        (1, 5_000),
        (6, 9_000),     # 5.000 + 2 giờ thêm x 2.000
        (10, 17_000),   # 5.000 + 6 x 2.000
    ])
    def test_positive_fee_for_typical_stays(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_hours_below_one_raise(self, hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", hours)

    @pytest.mark.parametrize("hours, expected", [
        (1, 5_000),     # mép dưới
        (4, 5_000),     # giờ cuối của gói đầu
        (5, 7_000),     # giờ đầu tiên tính thêm
        (16, 29_000),   # 5.000 + 12 x 2.000, sát trần
        (17, 30_000),   # 31.000 vượt trần -> 30.000
        (18, 30_000),   # đã chạm trần thì giữ nguyên
    ])
    def test_edge_package_boundary_and_cap(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected


class TestReq04CarFee:
    @pytest.mark.parametrize("hours, expected", [
        (1, 20_000),
        (2, 20_000),
        (3, 30_000),
        (10, 100_000),  # 20.000 + 8 x 10.000
    ])
    def test_positive_fee_for_typical_stays(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    @pytest.mark.parametrize("vehicle", ["TRUCK", "", "car"])
    def test_negative_unknown_vehicle_raises(self, vehicle):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(vehicle, 1)

    @pytest.mark.parametrize("hours, expected", [
        (2, 20_000),    # giờ cuối của gói đầu
        (3, 30_000),    # giờ đầu tiên tính thêm
        (19, 190_000),  # 20.000 + 17 x 10.000, sát trần
        (20, 200_000),  # đúng trần
        (21, 200_000),  # vượt trần -> 200.000
    ])
    def test_edge_package_boundary_and_cap(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    def test_edge_car_hours_below_one_raise(self):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("CAR", 0)


class TestReq05OccupancyRate:
    def test_positive_one_third_is_float(self):
        assert occupancy_rate(1, 3) == pytest.approx(33.3333, abs=1e-4)

    def test_positive_half_full(self):
        assert occupancy_rate(5, 10) == 50

    @pytest.mark.parametrize("capacity", [0, -1, -100])
    def test_negative_capacity_not_positive_raises(self, capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(1, capacity)

    @pytest.mark.parametrize("occupied, capacity, expected", [
        (0, 10, 0),       # bãi trống
        (10, 10, 100),    # bãi đầy
        (1, 1, 100),      # sức chứa nhỏ nhất hợp lệ
    ])
    def test_edge_empty_and_full_lot(self, occupied, capacity, expected):
        assert occupancy_rate(occupied, capacity) == expected
