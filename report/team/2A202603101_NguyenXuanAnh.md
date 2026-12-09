# Báo cáo cá nhân · Day 23

- MSSV: 2A202603101
- Họ và tên: Nguyễn Xuân Anh
- Tên nhóm: Nhom044 (K5 · L2)

## Phần việc và bằng chứng

Tôi phụ trách kiểm tra phần **Hồ sơ** trong `src/kiem_cabin.py` (`todo1_hoso_phieu`, `todo2_hoso_chia_tap_ma_tran`, `tuychon_danh_tinh_nang_cao`) và đối chiếu các cờ hồ sơ trên lô `lo/CAB-B01`.

- **TODO-1 (`todo1_hoso_phieu`):**
  - Chỉ kiểm tra các dòng `source=real` trong `hoso/manifest.csv`, tránh cờ nhầm dữ liệu synthetic (`syn_0001`–`syn_0003` không cần phiếu).
  - Kiểm tra theo thứ tự ưu tiên: `thieu_phieu` → `phieu_khong_ton_tai` → `phieu_sai_nguoi` → `phieu_khong_hop_le` (đủ 6 ô tick, `nguoi_tick=nguoi_tham_gia`, `trang_thai != da_rut`).
  - Sau khi hoàn thành, bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()`, giúp precision lô luyện tăng mạnh (loại bỏ các cờ nhầm trên synthetic).
  - Tham gia kiểm thử quy tắc nhờ AI viết trong `tests/test_prompt_ai.py` (2 test qua: 5 ca sai ra đủ 5 cờ, 5 ca đúng ra 0 cờ).
- **TODO-2 (`todo2_hoso_chia_tap_ma_tran`):**
  - Kiểm tra `hoso/chia_tap.csv`: phát hiện `synth_trong_test` (`syn_0001.png`, `syn_0002.png`, `syn_0003.png`, issue I-037) và `ro_ri_nguoi` (người `P002` xuất hiện ở cả `train` và `test`, issue I-038).
  - Đếm ma trận phủ `o_thieu` trên clip `source=real` theo `(phu_kien, light)` so với `hoso/muc_tieu.json`: phát hiện thiếu ở 3 ô `khau_trang|nang_gat` (0/10), `khau_trang|dem_ir` (7/10), `khau_trang|ham` (8/10) (issue I-039).
- **Tùy chọn nâng cao (`tuychon_danh_tinh_nang_cao`):**
  - Bắt thêm tên dạng chữ thường `tran.thi.binh_dms03.mp4` (`danh_tinh_ten_nang_cao`, I-041), tọa độ không có chữ GPS ở `cab_2078.mp4` (`danh_tinh_gps_nang_cao`, I-043) và biển số xe `30A-512.34` ở `cab_2076.mp4`/`cab_2276.mp4` (`danh_tinh_bien_so`, I-044).
  - Kiểm tra kỹ không cờ nhầm chuỗi `"GPS tắt"` khi không kèm tọa độ thật.
- **Kiểm chéo:** Đối chiếu bảng `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv` cho các issue I-031 đến I-044 trong `ket-qua/issue_list.csv` và kiểm chéo phần tổng hợp của Lê Ngọc Dũng.

## Điều rút ra

**Một cờ đúng về dữ liệu nhưng cần chú ý thứ tự xử lý: ma trận phủ và phiếu không hợp lệ (I-033, I-034, I-035, I-039).**

- Khi đếm ma trận phủ hiện tại, script đếm toàn bộ clip `source=real` trong `manifest.csv`, kể cả các clip của `P021` (đã rút đồng ý), `P026` (phiếu thiếu tick `rut_lai`) và `P045` (nhân viên tick hộ).
- Nếu không loại hoặc tạm giữ các clip mất/thiếu phiếu hợp lệ trước khi chốt số liệu ma trận, các ô như `khau_trang|ham` (đang đếm 8/10) có thể bị hụt thêm sau khi dọn dữ liệu.
- **Bài học:** Kiểm tra pháp lý/đồng ý (`Ô 2`) phải đi trước bước tính độ phủ (`Ô 1`), và mọi dữ liệu synthetic không được lọt vào `test` hay bị đòi phiếu đồng ý.
