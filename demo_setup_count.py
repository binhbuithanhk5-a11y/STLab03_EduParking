"""Demo chứng minh setup_method chạy MỘT LẦN cho MỖI test (câu 2.2 số 3)."""
from parking_app import ParkingLot

calls = []                                         # chỉ để đếm, không dùng để assert kết quả nghiệp vụ


class TestSetupCount:
    def setup_method(self):
        self.lot = ParkingLot(3)
        calls.append(1)
        print(f"  [setup_method] lan thu {len(calls)}")

    def test_positive_a(self):
        assert self.lot.occupied == 0

    def test_positive_b(self):
        assert self.lot.occupied == 0

    @staticmethod
    def teardown_method():
        print(f"  [teardown_method] tong so lan setup den luc nay = {len(calls)}")
