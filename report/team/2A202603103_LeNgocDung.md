# Báo cáo cá nhân · Day 23

- MSSV: 2A202603103
- Họ và tên: Lê Ngọc Dũng
- Tên nhóm: Nhom044 (K5 · L2)

## Phần việc và bằng chứng

Tôi phụ trách **xác nhận cờ, tổng hợp `ket-qua/issue_list.csv`, viết Ô 4 (`report/team/group_report.md`) và hoàn thiện `ket-qua/prompt_ai.md`**.

- **Tổng hợp `ket-qua/issue_list.csv`:**
  - Lập danh sách 44 issue (`I-001` đến `I-044`) bao phủ toàn bộ 65/65 cờ của `ket-qua/report_CAB-B01.csv` (trong đó gồm đủ 10 cờ OMS mức `cao`, 5 cờ OMS mức `tb`, 21 cờ DMS và 29 cờ Hồ sơ).
  - Đảm bảo mỗi dòng có đủ ảnh cắt trong `ket-qua/issue/` (hoặc bảng/khóa dòng/cột với cờ hồ sơ và bảng DMS), điều khoản guideline tương ứng, quyết định (`loi_that`), người xử lý và việc cần làm cụ thể.
  - Ghi chú rõ các cặp cờ cùng gốc (ví dụ I-015/I-016 ngáp lệch, I-022 `ear_vs_nhan` và `su_kien_vs_frame`, I-011 `ghe_tre_lech` và `seat_theo_hong`).
- **Tổng hợp Ô 4 và quyết định lô (`report/team/group_report.md`):**
  - Thống kê đầy đủ số mục quét, số cờ và số cờ mức cao cho cả 3 phần: Hồ sơ (29 cờ, 26 cao), DMS (21 cờ, 13 cao), OMS (15 cờ, 10 cao).
  - Ghi rõ phương pháp kiểm tay (mở 65/65 cờ và thêm mẫu 8 mục không bị cờ: 4 ảnh OMS 6, 10, 25, 39 và 4 clip DMS ngoài đoạn cờ), nêu rõ rủi ro bỏ lọt (box lỏng, người/vật không có nhãn, `head`/`gaze` sai, đảo L/R cổ tay).
  - Đưa ra quyết định **Rework** kèm 6 việc phải hoàn tất trước khi gửi khách (xoá 5 clip `P021`, tạm giữ 14 clip thiếu/lỗi phiếu, ẩn danh tên/GPS/biển số, sửa chia tập `syn_0001..0003` và `P002`, sửa 30 issue DMS/OMS, thu bổ sung 3 ô ma trận khẩu trang).
- **Quy tắc nhờ AI (`ket-qua/prompt_ai.md`):**
  - Viết prompt 4 phần (dữ liệu vào, quy tắc bám guideline Ô 2, định dạng `flag(...)`, ràng buộc) chỉ dùng schema và dữ liệu giả danh `P9xx`/`C9xx`.
  - Ghi nhận kết quả chạy `tests/test_prompt_ai.py`: 5 ca sai ra đủ 5 cờ đúng mã, 5 ca đúng (gồm synthetic và phiếu hợp lệ) ra 0 cờ.
- **Kiểm chéo:** Kiểm chéo phần Hồ sơ của Nguyễn Xuân Anh và rà soát đối chiếu số liệu giữa `report_CAB-B01.csv`, `issue_list.csv` và `group_report.md`.

## Điều rút ra

**Sự khác biệt giữa "65 cờ" trên script và "44 issue" khi giao việc cho team sửa lỗi.**

- Một lỗi thực tế có thể kích hoạt nhiều quy tắc cùng lúc (ví dụ sự kiện ngáp đặt lệch ở `cab_1001` tạo cả `su_kien_vs_frame` và `frame_thieu_su_kien`; hay nhiều clip cùng trỏ về một mã phiếu hỏng như `C021`, `C026`, `C045`).
- Nếu chuyển nguyên 65 cờ rời rạc cho Annotator hoặc Data steward, người sửa dễ xử lý trùng lặp hoặc sửa nhầm chỗ (như ca `cab_1003` 154–171 cần sửa điểm Bài 3 chứ không sửa nhãn `eye`).
- Việc gom nhóm theo gốc lỗi trong `issue_list.csv` và nêu rõ phần script không thấy được ở Ô 4 giúp quyết định **Rework** có cơ sở rõ ràng và bám sát thực tế sản xuất.
