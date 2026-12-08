"""Demo mutant 'bỏ mức trần' và coverage 100% vẫn lọt lỗi (Bài 3.8) - test chạy hết nhánh nhưng không assert."""
from parking_app import parking_fee


def test_runs_everything_but_checks_nothing():
    parking_fee("MOTORBIKE", 1)
    parking_fee("MOTORBIKE", 30)
    parking_fee("CAR", 1)
    parking_fee("CAR", 30)
    for bad in (("TRUCK", 1), ("CAR", 0)):
        try:
            parking_fee(*bad)
        except ValueError:
            pass
