"""Xuất lại reports/v1 (trên parking_app_v1.py chưa sửa) và reports/v2 (trên parking_app.py đã sửa).

Chạy:  python make_reports.py
Mỗi phiên bản được chạy trong một thư mục tạm riêng, trong đó nguồn được đặt tên parking_app.py để test import đúng.
"""
import os
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = {"v1": "parking_app_v1.py", "v2": "parking_app.py"}
TESTS = ["test_functions.py", "test_parking.py"]

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import sys
sys.path.insert(0, str(ROOT))
from requirements_def import REQUIREMENTS
from test_report import build_report

for version, source in SOURCES.items():
    with tempfile.TemporaryDirectory() as tmp:
        for name in TESTS + ["test_report.py"]:
            shutil.copy(ROOT / name, tmp)
        shutil.copy(ROOT / source, Path(tmp) / "parking_app.py")
        cwd = os.getcwd()
        os.chdir(tmp)
        sys.path.insert(0, tmp)
        try:
            sys.modules.pop("test_report", None)
            from test_report import build_report as build
            build(f"EduParking {version}", "parking_app", TESTS, REQUIREMENTS, str(ROOT / "reports" / version))
        finally:
            sys.path.remove(tmp)
            os.chdir(cwd)
