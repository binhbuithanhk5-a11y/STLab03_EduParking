"""Bài 3 (Problem Solving): bản NGUYÊN MẪU các thay đổi được đề xuất + test minh chứng.

Đây là minh chứng cho phần phân tích, KHÔNG thuộc bộ test chấm điểm Phần 1 và KHÔNG sửa parking_app.py.
Expected tính tay từ luật mới, ghi chú bên cạnh dữ liệu.
"""
from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot, is_valid_plate, parked_hours, parking_fee

T0 = datetime(2026, 3, 1, 8, 0)


# ---------- 3.1 Miễn phí 15 phút đầu ----------
def fee_with_grace(vehicle, time_in, time_out, grace_minutes=15):
    """Gửi không quá 15 phút -> 0đ. Miễn phí xét TRƯỚC, mức trần vẫn do parking_fee áp dụng sau."""
    parked_hours(time_in, time_out)                               # vẫn kiểm INVALID_TIME
    if (time_out - time_in) <= timedelta(minutes=grace_minutes):
        return 0
    return parking_fee(vehicle, parked_hours(time_in, time_out))


class TestPs31Grace15Minutes:
    @pytest.mark.parametrize("minutes, seconds, expected", [
        (0, 0, 0),          # vào ra cùng lúc
        (14, 59, 0),        # dưới 15 phút
        (15, 0, 0),         # ĐÚNG 15 phút: "không quá 15 phút" -> miễn phí
        (15, 1, 5_000),     # quá 15 phút 1 giây -> tính tối thiểu 1 giờ xe máy
        (16, 0, 5_000),
        (60, 0, 5_000),     # 60 phút vẫn 1 giờ (REQ-02 không đổi)
    ])
    def test_edge_motorbike_around_grace_boundary(self, minutes, seconds, expected):
        out = T0 + timedelta(minutes=minutes, seconds=seconds)
        assert fee_with_grace("MOTORBIKE", T0, out) == expected

    def test_edge_grace_does_not_hide_invalid_time(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            fee_with_grace("CAR", T0, T0 - timedelta(minutes=1))

    def test_positive_long_stay_still_hits_cap(self):
        assert fee_with_grace("MOTORBIKE", T0, T0 + timedelta(hours=17)) == 30_000


# ---------- 3.2 Biển số gõ chữ thường ----------
def normalize_plate(plate):
    """Quyết định A (đề xuất): chuẩn hóa về chữ hoa + bỏ khoảng trắng đầu/cuối trước khi kiểm tra."""
    return plate.strip().upper()


class TestPs32LowercasePlate:
    def test_decision_a_normalized_lowercase_is_valid(self):
        assert is_valid_plate(normalize_plate("59a-12345"))

    def test_decision_a_in_lowercase_out_uppercase_same_vehicle(self):
        lot = ParkingLot(2)
        lot.check_in(normalize_plate("59a-12345"), "CAR", T0)
        fee = lot.check_out(normalize_plate("59A-12345"), T0 + timedelta(hours=1))
        assert fee == 20_000 and lot.occupied == 0

    def test_decision_b_current_rule_rejects_lowercase_at_check_in(self):
        lot = ParkingLot(2)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            lot.check_in("59a-12345", "CAR", T0)

    def test_decision_b_current_rule_check_out_with_other_case_not_inside(self):
        lot = ParkingLot(2)
        lot.check_in("59A-12345", "CAR", T0)
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            lot.check_out("59a-12345", T0 + timedelta(hours=1))


# ---------- 3.5 Đổi giá CAR: 25.000đ / 2 giờ đầu, trần 250.000đ ----------
def parking_fee_new_car(hours):
    base, base_hours, extra, cap = 25_000, 2, 10_000, 250_000
    return min(base + max(0, hours - base_hours) * extra, cap)


class TestPs35CarPriceChange:
    @pytest.mark.parametrize("hours, expected", [
        (1, 25_000),
        (2, 25_000),
        (3, 35_000),        # 25.000 + 1 x 10.000
        (24, 245_000),      # 25.000 + 22 x 10.000, sát trần
        (25, 250_000),      # 255.000 vượt trần -> 250.000
    ])
    def test_edge_new_car_price_and_cap(self, hours, expected):
        assert parking_fee_new_car(hours) == expected

    def test_positive_motorbike_unchanged_by_car_price_change(self):
        assert parking_fee("MOTORBIKE", 5) == 7_000


# ---------- 3.6 Qua đêm nhiều ngày: trần theo LƯỢT hay theo NGÀY ----------
def fee_cap_per_trip(vehicle, hours):
    return parking_fee(vehicle, hours)


def fee_cap_per_day(vehicle, hours):
    full_days, rest = divmod(hours, 24)
    total = full_days * parking_fee(vehicle, 24)
    return total + (parking_fee(vehicle, rest) if rest else 0)


class TestPs36MultiDayCap:
    @pytest.mark.parametrize("vehicle, hours, expected", [
        ("MOTORBIKE", 30, 30_000),      # cách hiểu A: 1 trần cho cả lượt
        ("CAR", 30, 200_000),
    ])
    def test_interpretation_a_cap_per_trip(self, vehicle, hours, expected):
        assert fee_cap_per_trip(vehicle, hours) == expected

    @pytest.mark.parametrize("vehicle, hours, expected", [
        ("MOTORBIKE", 30, 39_000),      # B: 24h -> trần 30.000; 6h dư -> 5.000 + 2 x 2.000 = 9.000
        ("CAR", 30, 260_000),           # B: 24h -> trần 200.000; 6h dư -> 20.000 + 4 x 10.000 = 60.000
        ("MOTORBIKE", 48, 60_000),      # B: 2 ngày đầy -> 2 x 30.000
    ])
    def test_interpretation_b_cap_per_day(self, vehicle, hours, expected):
        assert fee_cap_per_day(vehicle, hours) == expected


# ---------- 3.3 Check-out với giờ ra sai (đồng hồ lệch) ----------
class TestPs33WrongClock:
    def setup_method(self):
        self.lot = ParkingLot(2)
        self.lot.check_in("59A-12345", "CAR", T0)

    def test_negative_invalid_time_changes_nothing(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out("59A-12345", T0 - timedelta(minutes=10))
        assert (self.lot.occupied, self.lot.revenue) == (1, 0)
        assert "59A-12345" in self.lot.inside

    def test_positive_retry_with_correct_time_succeeds_after_invalid_time(self):
        with pytest.raises(ValueError):
            self.lot.check_out("59A-12345", T0 - timedelta(minutes=10))
        assert self.lot.check_out("59A-12345", T0 + timedelta(minutes=90)) == 20_000
        assert (self.lot.occupied, self.lot.revenue) == (0, 20_000)

    def test_edge_equal_time_is_not_invalid(self):
        assert self.lot.check_out("59A-12345", T0) == 20_000      # 0 phút -> tối thiểu 1 giờ (REQ-02)
