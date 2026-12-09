# Báo cáo cá nhân · Day 23

- MSSV: 2A202603191
- Họ và tên: Nguyễn Bảo Khánh
- Tên nhóm: Nhom044 (K5 · L2)

## Phần việc và bằng chứng

Tôi phụ trách phần **DMS và Bài 3** trong `src/kiem_cabin.py` (`todo3_dms_su_kien_vs_frame`, `todo4_dms_ear`, `todo5_bai3_cau_truc`, `tuychon_dms_mar_kich_ban`, `tuychon_bai3_vi_tri`) và xác nhận các cờ DMS trên lô `lo/CAB-B01`.

- **TODO-3 (`todo3_dms_su_kien_vs_frame`):**
  - Đối chiếu hai chiều giữa `dms/events.csv` và `dms/frames.csv` (bỏ qua sự kiện quá ngắn đã bị `dms_bang_su_kien` cờ để tránh trùng lặp).
  - Kiểm tra giá trị nhãn hợp lệ (`gia_tri_khong_hop_le`, I-023 tại `cab_1004` frame 300–304) và sự kiện cùng loại chồng lấn (`chong_lan`, I-028 tại `cab_1007` dòng 9–10).
  - Bắt được sự kiện ngáp đặt lệch ở `cab_1001` (I-015, I-016) và thiếu sự kiện `eyes_closed` ở `cab_1003` (I-020).
- **TODO-4 (`todo4_dms_ear`):**
  - Tính ngưỡng EAR riêng cho từng clip và từng mắt bằng 45% trung vị EAR các frame mở (khi đủ số mẫu), tránh cờ nhầm người đeo kính có EAR mở tự nhiên thấp hơn (như `cab_1003` ở mức ~0,21 so với ~0,30 ở người không đeo kính).
  - Phát hiện `ear_vs_nhan` tại `cab_1004` 92–109 (I-022) và `cab_1003` 154–171 (I-021).
- **TODO-5 (`todo5_bai3_cau_truc`):**
  - Kiểm tra cấu trúc 7 skeleton và 50 điểm Bài 3 trong `dms/face_points.csv`: trùng Point ID (`trung_point_id`, I-025), vừa `occluded` vừa `outside` (`occ_va_out`, I-026), thiếu skeleton (`thieu_skeleton`, I-027), đảo trái/phải theo ảnh (`dao_trai_phai`, I-019).
- **Tùy chọn nâng cao (`tuychon_dms_mar_kich_ban`, `tuychon_bai3_vi_tri`):**
  - Bắt `mar_vs_nhan` ở `cab_1008` 124–175 (I-030) khi MAR ~1,0 nhưng nhãn ghi `talk`.
  - Bắt `nhay_diem` ở `cab_1001` frame 180 (I-017) và `diem_ngoai_hop` ở `cab_1007` frame 90 (I-029).
- **Xác nhận & kiểm chéo:** Xuất biểu đồ `xem.py ear` và ảnh `xem.py dms` lưu trong `ket-qua/issue/` (`dms_cab_1001_*` đến `dms_cab_1008_*`), ghi issue I-015 đến I-030. Kiểm chéo phần OMS của Nguyễn Sỹ Kiên.

## Điều rút ra

**Cờ `ear_vs_nhan` tại `cab_1003` frame 154–171 (I-021) là bài học điển hình về việc phải mở ảnh trước khi sửa nhãn.**

- Nếu chỉ nhìn cờ `ear_vs_nhan` (nhãn `eye=open` nhưng EAR tụt xuống ~0,03), rất dễ kết luận nhầm là nhãn `eye` sai và sửa hàng loạt thành `closed`.
- Khi mở biểu đồ `xem.py ear` (`ket-qua/issue/dms_cab_1003_ear.png`), chỉ đường `mattrai` tụt mạnh, còn `matphai` vẫn giữ ổn định quanh 0,21.
- Mở tiếp frame 160 bằng `xem.py dms` (`ket-qua/issue/dms_cab_1003_f160.png`), thấy vết lóa trên tròng kính bên trái ảnh kéo các điểm mí sát lại nhau.
- **Cách xử lý:** Giữ nguyên nhãn `eye=open` (đúng với mắt thật và đúng kịch bản DMS-03), chỉ yêu cầu annotator đặt lại điểm Bài 3 cho `mattrai` ở đoạn 154–171.
