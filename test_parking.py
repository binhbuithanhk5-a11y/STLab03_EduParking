"""Unit test cho PHẦN B (REQ-04 check-in, REQ-06 đến REQ-12): lớp ParkingLot có state.

Mỗi test nhận một ParkingLot MỚI từ setup_method nên các test độc lập, chạy thứ tự nào cũng được.
"""
from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot

TIME_IN = datetime(2026, 3, 1, 8, 0)
PLATE = "59A-12345"
OTHER = "51B-67890"


def after(minutes):
    return TIME_IN + timedelta(minutes=minutes)


class LotCase:
    """Setup dùng chung: bãi sức chứa 3, trống, chưa có nợ/danh sách đen."""

    def setup_method(self):
        self.lot = ParkingLot(3)


class TestReq04CheckInVehicle(LotCase):
    def test_negative_unknown_vehicle_check_in_raises(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(PLATE, "TRUCK", TIME_IN)

    def test_negative_unknown_vehicle_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "TRUCK", TIME_IN)
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    @pytest.mark.parametrize("vehicle", ["MOTORBIKE", "CAR"])
    def test_positive_valid_vehicle_types_can_check_in(self, vehicle):
        self.lot.check_in(PLATE, vehicle, TIME_IN)
        assert self.lot.inside[PLATE][0] == vehicle


class TestReq06CanEnter(LotCase):
    def test_positive_clean_valid_plate_can_enter(self):
        assert self.lot.can_enter(PLATE)

    def test_negative_invalid_plate_cannot_enter(self):
        assert not self.lot.can_enter("59a-12345")

    def test_negative_blacklisted_plate_cannot_enter(self):
        self.lot.blacklist.add(PLATE)
        assert not self.lot.can_enter(PLATE)

    @pytest.mark.parametrize("debt, expected", [
        (0, True),
        (99_999, True),      # DƯỚI 100.000 -> được vào
        (100_000, False),    # đúng 100.000 -> KHÔNG được vào
        (100_001, False),
    ])
    def test_edge_debt_around_100000(self, debt, expected):
        self.lot.debts[PLATE] = debt
        assert self.lot.can_enter(PLATE) is expected

    def test_negative_blacklisted_check_in_raises_not_allowed(self):
        self.lot.blacklist.add(PLATE)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE, "CAR", TIME_IN)

    def test_negative_invalid_plate_check_in_raises_not_allowed(self):
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in("59a-12345", "CAR", TIME_IN)

    def test_edge_debt_at_limit_check_in_raises_and_keeps_state(self):
        self.lot.debts[PLATE] = 100_000
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE, "CAR", TIME_IN)
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    def test_edge_debt_just_below_limit_can_check_in(self):
        self.lot.debts[PLATE] = 99_999
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        assert PLATE in self.lot.inside

    def test_edge_not_allowed_is_checked_before_invalid_vehicle(self):
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in("bad-plate", "TRUCK", TIME_IN)


class TestReq07CheckInSuccess(LotCase):
    def test_positive_vehicle_is_recorded(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        assert self.lot.inside == {PLATE: ("CAR", TIME_IN)}

    def test_positive_occupied_increases_by_one(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        assert self.lot.occupied == 1

    def test_positive_two_different_vehicles_count_two(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        self.lot.check_in(OTHER, "MOTORBIKE", TIME_IN)
        assert self.lot.occupied == 2

    def test_edge_last_free_slot_can_be_taken(self):
        lot = ParkingLot(1)
        lot.check_in(PLATE, "CAR", TIME_IN)
        assert lot.occupied == 1


class TestReq08LotFull(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot = ParkingLot(1)
        self.lot.check_in(PLATE, "CAR", TIME_IN)       # bãi 1 chỗ đã đầy

    def test_negative_full_lot_raises_lot_full(self):
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(OTHER, "CAR", TIME_IN)

    def test_negative_full_lot_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_in(OTHER, "CAR", TIME_IN)
        assert self.lot.occupied == 1
        assert list(self.lot.inside) == [PLATE]

    def test_edge_lot_full_wins_over_already_inside(self):
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(PLATE, "CAR", TIME_IN)

    def test_edge_invalid_vehicle_wins_over_lot_full(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(OTHER, "TRUCK", TIME_IN)

    def test_edge_not_allowed_wins_over_lot_full(self):
        self.lot.blacklist.add(OTHER)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(OTHER, "CAR", TIME_IN)

    def test_positive_free_slot_after_check_out(self):
        self.lot.check_out(PLATE, after(60))
        self.lot.check_in(OTHER, "CAR", after(61))
        assert self.lot.occupied == 1


class TestReq09AlreadyInside(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", TIME_IN)

    def test_negative_same_plate_raises_already_inside(self):
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(PLATE, "CAR", after(10))

    def test_negative_same_plate_keeps_occupied(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "CAR", after(10))
        assert self.lot.occupied == 1

    def test_negative_same_plate_keeps_original_record(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "MOTORBIKE", after(10))
        assert self.lot.inside == {PLATE: ("CAR", TIME_IN)}

    def test_edge_repeated_attempts_never_change_occupied(self):
        for _ in range(3):
            with pytest.raises(ValueError, match="ALREADY_INSIDE"):
                self.lot.check_in(PLATE, "CAR", after(10))
        assert self.lot.occupied == 1

    def test_positive_after_check_out_same_plate_can_return(self):
        self.lot.check_out(PLATE, after(30))
        self.lot.check_in(PLATE, "CAR", after(40))
        assert self.lot.occupied == 1


class TestReq10CheckOut(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", TIME_IN)

    def test_positive_returns_fee(self):
        assert self.lot.check_out(PLATE, after(90)) == 20_000        # 2 giờ xe hơi

    def test_positive_occupied_decreases_and_vehicle_removed(self):
        self.lot.check_out(PLATE, after(90))
        assert self.lot.occupied == 0
        assert PLATE not in self.lot.inside

    def test_positive_revenue_after_one_check_out(self):
        self.lot.check_out(PLATE, after(90))
        assert self.lot.revenue == 20_000

    def test_positive_revenue_accumulates_over_two_vehicles(self):
        self.lot.check_in(OTHER, "MOTORBIKE", TIME_IN)
        self.lot.check_out(PLATE, after(90))            # +20.000
        self.lot.check_out(OTHER, after(300))           # 5 giờ xe máy = +7.000
        assert self.lot.revenue == 27_000

    @pytest.mark.parametrize("minutes, fee", [(60, 20_000), (120, 20_000), (121, 30_000)])
    def test_edge_fee_around_hour_boundaries(self, minutes, fee):
        assert self.lot.check_out(PLATE, after(minutes)) == fee

    def test_negative_time_out_before_time_in_raises_invalid_time(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out(PLATE, TIME_IN - timedelta(minutes=5))

    def test_negative_invalid_time_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_out(PLATE, TIME_IN - timedelta(minutes=5))
        assert PLATE in self.lot.inside
        assert self.lot.occupied == 1
        assert self.lot.revenue == 0


class TestReq11CheckOutNotInside(LotCase):
    def test_negative_unknown_plate_raises_not_inside(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE, TIME_IN)

    def test_negative_unknown_plate_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_out(PLATE, TIME_IN)
        assert self.lot.occupied == 0
        assert self.lot.revenue == 0

    def test_edge_second_check_out_raises_and_revenue_not_doubled(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        self.lot.check_out(PLATE, after(60))
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE, after(60))
        assert self.lot.revenue == 20_000
        assert self.lot.occupied == 0


class TestReq12LostTicket(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", TIME_IN)

    def test_positive_lost_ticket_adds_surcharge_to_fee(self):
        assert self.lot.check_out(PLATE, after(60), lost_ticket=True) == 70_000   # 20.000 + 50.000

    def test_positive_lost_ticket_adds_surcharge_to_revenue(self):
        self.lot.check_out(PLATE, after(60), lost_ticket=True)
        assert self.lot.revenue == 70_000

    def test_positive_default_has_no_surcharge(self):
        assert self.lot.check_out(PLATE, after(60)) == 20_000
        assert self.lot.revenue == 20_000

    def test_edge_explicit_false_has_no_surcharge(self):
        assert self.lot.check_out(PLATE, after(60), lost_ticket=False) == 20_000

    def test_edge_surcharge_is_added_after_the_cap(self):
        self.lot.check_in(OTHER, "MOTORBIKE", TIME_IN)
        fee = self.lot.check_out(OTHER, after(17 * 60), lost_ticket=True)   # trần 30.000 + 50.000
        assert fee == 80_000
        assert self.lot.revenue == 80_000

    def test_edge_revenue_accumulates_lost_and_normal_tickets(self):
        self.lot.check_in(OTHER, "MOTORBIKE", TIME_IN)
        self.lot.check_out(PLATE, after(60), lost_ticket=True)    # 70.000
        self.lot.check_out(OTHER, after(60))                      # 5.000
        assert self.lot.revenue == 75_000

    def test_negative_lost_ticket_on_unknown_plate_still_raises(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(OTHER, after(60), lost_ticket=True)
        assert self.lot.revenue == 0
