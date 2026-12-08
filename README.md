# STLab03 – Unit Testing & Assertions (EduParking)

Bài tập Software Testing: unit test cho ứng dụng giữ xe EduParking bằng Python + pytest, xuất Test Report, tìm lỗi, sửa và chạy regression.

**Sinh viên:** `23110134` – `Bùi Thanh Bình` · **Lớp:** `23TTH1` · **GitHub:** https://github.com/binhbuithanhk5-a11y/STLab03_EduParking

## Cấu trúc

| File / thư mục | Nội dung |
|---|---|
| `parking_app_v1.py` | EduParking v1 gốc (có 4 lỗi) – giữ làm bằng chứng |
| `parking_app.py` | EduParking v2 – đã sửa 4 lỗi |
| `test_functions.py` | Unit test REQ-01 → REQ-05 (hàm thuần) |
| `test_parking.py` | Unit test REQ-04, REQ-06 → REQ-12 (lớp `ParkingLot`, dùng `setup_method`) |
| `test_report.py`, `requirements_def.py`, `make_reports.py` | Sinh Test Report (Excel, HTML, CSV, XML, PNG) |
| `reports/v1`, `reports/v2` | Test Report lần 1 (trước khi sửa) và lần 2 (sau khi sửa) |
| `reports/mutants.csv` | Kết quả 10 mutant trên v2 |
| `demo_*.py`, `ps_prototypes.py` | Minh chứng cho Phần 2, 3, 4 (không thuộc bộ test chấm điểm) |
| `23110134_BuiThanhBinh_STLab03.ipynb` | Notebook đã chạy, còn output |

## Cách chạy (môi trường sạch)

```bash
pip install -r requirements.txt
pytest test_functions.py test_parking.py        # chạy trên parking_app.py (v2): 108 PASS
python make_reports.py                          # xuất lại reports/v1 và reports/v2
```

Notebook chạy được trên Google Colab/Jupyter: mở file `.ipynb` và chạy từ trên xuống (Shift+Enter).

## Kết quả

| Phiên bản | Executed | PASS | FAIL | BLOCKED | Pass rate | REQ covered | Line cov | Branch cov |
|---|---|---|---|---|---|---|---|---|
| v1 (chưa sửa) | 108 | 95 | 13 | 0 | 88,0% | 12/12 | 100% | 100% |
| v2 (đã sửa) | 108 | 108 | 0 | 0 | 100% | 12/12 | 100% | 100% |

* 108 test: 28 positive · 35 negative · 45 edge.
* 4 defect: **DEF-01** (REQ-06, nợ đúng 100.000đ vẫn được vào – `<=` thay vì `<`), **DEF-02** (REQ-02, 60 phút tính 2 giờ – `minutes // 60 + 1`), **DEF-03** (REQ-09, `occupied` tăng trước khi báo `ALREADY_INSIDE`), **DEF-04** (REQ-12, phụ thu mất vé không vào doanh thu).
* Mutant: 10/10 bị phát hiện trên v2.

Nguyên tắc: expected suy ra từ requirement; không sửa test để FAIL thành PASS; `parking_app.py` chỉ sửa sau khi đã xuất Test Report lần 1.




