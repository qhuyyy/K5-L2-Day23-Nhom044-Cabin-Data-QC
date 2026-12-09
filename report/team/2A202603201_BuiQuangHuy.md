# Báo cáo cá nhân · Day 23

- MSSV: 2A202603201
- Họ và tên: Bùi Quang Huy
- Tên nhóm: Nhom044 (K5 · L2)

## Phần việc và bằng chứng

Tôi phụ trách setup môi trường, tích hợp script QC, chạy grader trên lô luyện và soát fork trước khi nộp. Khi viết code, tôi dùng trợ lý AI (Claude Code). Tôi chỉ đưa cho trợ lý schema, code và dữ liệu mô phỏng của bài. Sau mỗi bước, tôi chạy grader và mở ảnh để kiểm lại.

- **Setup.**
  - Tạo `.venv` (Python 3.14), cài `requirements.txt` và `opencv-python`.
  - Chạy bản gốc trên CAB-L01: ra 30 cờ, precision 26,7%, recall 30,8%, khớp README.
  - Trên Windows, script lỗi `UnicodeEncodeError` khi in tiếng Việt ra console. Lỗi nằm ở bảng mã console, không phải ở code; đặt `PYTHONUTF8=1` là chạy được. Tôi đã báo cách xử lý này cho cả nhóm.
- **Tích hợp `src/kiem_cabin.py`.** Mỗi khi thêm một TODO, tôi chạy lại `cham_report.py` trên CAB-L01 và ghi chỉ số:

  | Mốc | Cờ | Precision | Recall bắt buộc | Điểm script |
  |---|---|---|---|---|
  | Bản gốc | 30 | 26,7% | 30,8% | 0/40 |
  | + TODO-3, 4 | 35 | 33,3% | 42,3% | 0/40 |
  | + TODO-1 (bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`) | 24 | 92,9% | 50,0% | 25/40 |
  | + TODO-2 | 30 | 95,0% | 73,1% | 33/40 |
  | + TODO-5 | 33 | 95,7% | 84,6% | 33/40 |
  | + TODO-7 | 35 | 96,0% | 92,3% | 40/40 |
  | + TODO-6 | 37 | 96,3% | 100% | 40/40 |
  | + tùy chọn (thay checker danh tính cơ bản) | 43 | 100% | 100% | 40/40; điểm cộng 5/5 |

- **Sửa các cờ nhầm lộ ra khi tích hợp:**
  - `cab_9004 53-53`: chiều sự kiện → frame cờ lặp một sự kiện đã bị cờ `su_kien_qua_ngan`. Sửa bằng cách bỏ qua sự kiện quá ngắn.
  - Hai cờ `thieu_mat_na` nhầm: ảnh 3 gán sai seat, ảnh 13 có hai vai bị che. Sửa bằng hai điều kiện loại trừ, xem `todo6_bai2_mat_na`.
  - Cờ nhầm "GPS tắt" của checker danh tính cơ bản. Sửa bằng cách chỉ cờ khi có toạ độ thật.
- **Soát fork:**
  - Chạy lại `ket-qua/report_CAB-B01.csv` từ commit cuối và so với bản cũ: giống hệt, 65 cờ.
  - Chạy toàn bộ `tests/`: 10 test qua.
  - Kiểm tra fork đang public, rồi push lên `main`.
- **Kiểm chéo phần DMS của Nguyễn Bảo Khánh.** Tôi mở biểu đồ EAR/MAR của `cab_1001`, `cab_1003`, `cab_1004`, `cab_1008` để xác nhận các issue I-015 đến I-022 và I-030 trong `ket-qua/issue_list.csv`.

## Điều rút ra

**Một cờ đúng nhưng phải sửa khác chỗ: `cab_1003 154-171`, `ear_vs_nhan` (I-021).**

- **Vì sao bị cờ:** nhãn ghi `eye=open` nhưng EAR tụt xuống khoảng 0,03.
- **Cách đọc vội:** "mắt nhắm thật, nhãn sai, sửa thành `closed`".
- **Khi mở biểu đồ `xem.py ear`:**
  - Chỉ đường `mattrai` tụt, `matphai` vẫn ở mức mở, khoảng 0,21.
  - Người trong clip đeo kính (kịch bản DMS-03).
  - Frame 160 mở bằng `xem.py dms` có vết lóa trên tròng kính bên trái ảnh, các điểm mí bị kéo sát lại.
- **Kết luận:** nhãn `eye=open` đúng. Lỗi nằm ở điểm Bài 3 của `mattrai`, nên việc cần làm là đặt lại điểm, giữ nguyên nhãn.
- **Nếu sửa hàng loạt theo cờ,** đoạn này sẽ bị đổi sai thành `closed`. Lỗi đó còn tạo ra một sự kiện nhắm mắt giả, trong khi kịch bản DMS-03 chỉ có 2 lần nhắm.

**Bài học về ngưỡng.**
- Clip này có mức EAR lúc mở khoảng 0,21, thấp hơn hẳn các clip không đeo kính (khoảng 0,30).
- Ngưỡng chung 0,2 sẽ cờ gần hết clip. Ngưỡng 45% trung vị của từng clip và từng mắt (khoảng 0,094) thì chỉ cờ đúng đoạn lóa.
- Trên lô luyện cũng có một bẫy đúng kiểu này (CAB-L01-005), và script của nhóm không cờ nhầm nó.

**Phần có thể bỏ lọt mà tôi sẽ theo dõi:**
- Script không kiểm được box lỏng hoặc lệch, và không kiểm đảo L/R ở cổ tay. Việc không kiểm cổ tay là cố ý, để không cờ nhầm ca khoanh tay.
- Ở vòng Rework, tôi đề xuất người kiểm mở thêm một mẫu ngẫu nhiên khoảng 10% ảnh không bị cờ.
- Sau khi loại các clip mất phiếu (P021, P026, P045), cần đếm lại ma trận phủ.
