# Báo cáo cá nhân · Day 23

- MSSV: 2A202603245
- Họ và tên: Nguyễn Sỹ Kiên
- Tên nhóm: Nhom044 (K5 · L2)

## Phần việc và bằng chứng

Tôi phụ trách phần **OMS, Bài 2 và Bài 4** trong `src/kiem_cabin.py` (`todo6_bai2_mat_na`, `todo7_bai4_pose`, `tuychon_oms_nang_cao`, `do_lech_trong_ghe`) và mở ảnh xác nhận toàn bộ 15 cờ OMS trên `lo/CAB-B01`.

- **TODO-6 (`todo6_bai2_mat_na`):**
  - Kiểm tra mặt nạ dây an toàn từ `oms/instances_default.json` (COCO 1.0): `thieu_mat_na` khi `belt=fastened` nhưng không có mặt nạ `diagonal` cùng ghế (I-004 tại ảnh 17).
  - Loại trừ hợp lệ để tránh cờ nhầm: không cờ `thieu_mat_na` khi cả 2 vai bị che/ngoài ảnh (như ảnh 33 `ann=219`, vốn là `belt_khong_can_cu`) hoặc khi box `person` đang gán sai ghế.
  - Bắt `mat_na_trung` khi hai mặt nạ cùng `seat` và `part` chồng IoU cao (I-005 tại ảnh 19) và `mat_na_phu_tay` khi mặt nạ phủ vùng cổ tay visible (I-006 tại ảnh 21).
- **TODO-7 (`todo7_bai4_pose`):**
  - Kiểm tra 17 điểm pose trong `oms/pose_points.csv` nối qua `person_ann_id`: `thieu_pose` (I-010 tại ảnh 31), `pose_occ_out` (I-008 tại ảnh 26), `pose_thieu_scope` khi `< 6` điểm visible nhưng thiếu `UNCERTAIN_SCOPE` (I-009 tại ảnh 28).
  - Kiểm tra `pose_dao_lr` tại vai (6/7) và hông (12/13) theo quy ước `L = trái ảnh = số lẻ` (I-007 tại ảnh 23). Cố ý không kiểm đảo L/R ở cổ tay/cổ chân để không cờ nhầm ca khoanh tay.
- **Tùy chọn nâng cao (`tuychon_oms_nang_cao`, `do_lech_trong_ghe`):**
  - Kiểm tra `seat_theo_hong` (I-011, I-014), `belt_khong_can_cu` khi hai vai bị che nhưng vẫn gán `fastened` (I-012 tại ảnh 33), và `ghe_tre_khong_tre` bằng đo độ lệch pixel trong ghế trẻ em (I-013 tại ảnh 36; các ghế trống thật ở ảnh 10, 18, 37 không bị cờ nhầm).
- **Xác nhận & kiểm chéo:** Mở tất cả 15 cờ OMS (gồm đủ 10 cờ mức `cao`) bằng `xem.py oms`, lưu 14 ảnh cắt `ket-qua/issue/oms_*.png`, hoàn thiện I-001 đến I-014 trong `ket-qua/issue_list.csv`. Kiểm chéo phần setup/script của Bùi Quang Huy.

## Điều rút ra

**Hai tình huống dễ cờ nhầm ở OMS nếu viết quy tắc máy móc:**

1. **Đảo L/R ở cổ tay khi khoanh tay và camera trần:** Lô CAB-B01 dùng camera trần nhìn về phía sau, nên `S1` (ghế lái) và `S3` nằm bên phải ảnh (khác Day 22). Mọi quy tắc vùng ghế phải đọc động từ `oms/so_do_ghe.json` và dùng tọa độ hông (12/13) thay vì đầu (như I-014 ở ảnh 38: đầu nghiêng sang S4 nhưng hông và dây ở S3). Đồng thời, chỉ kiểm `pose_dao_lr` ở vai/hông để tránh cờ nhầm khi người ngồi khoanh tay.
2. **Ghế trẻ em trống vs trẻ chưa được gán nhãn (`ghe_tre_khong_tre`):** Khi đo độ lệch chuẩn pixel trong vùng `child_seat` (ngưỡng 15), ghế trống có độ lệch thấp (~3) còn ghế có trẻ có độ lệch ~28–32. Tuy nhiên, rủi ro là nếu ảnh thật có ghế bọc hoa văn phức tạp, ngưỡng cố định 15 có thể báo nhầm và cần hiệu chỉnh lại.
