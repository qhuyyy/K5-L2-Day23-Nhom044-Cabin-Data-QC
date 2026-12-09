# Quy tắc nhờ AI viết: kiểm phiếu đồng ý (TODO-1 · Ô 2)

Trợ lý dùng: Claude Code, chạy trong VS Code. Chỉ dán schema (tên cột) và dòng mẫu đã giả danh hoá (P9xx, C9xx).
Không dán ảnh, video hay tên thật.
Code nằm ở `src/kiem_cabin.py` → `todo1_hoso_phieu`. Bộ thử nằm ở `tests/test_prompt_ai.py`.

## Prompt (4 phần)

```
Viết hàm Python todo1_hoso_phieu(L) cho script QC lô cabin.

1. DỮ LIỆU VÀO
- L["manifest"]: list dict từ hoso/manifest.csv, cột: file, person_id, scenario, camera, light,
  source (real | synth), consent_id (có thể trống), ghi_chu.
- L["phieu"]: dict consent_id -> dòng hoso/phieu_dong_y.csv, cột: consent_id, person_id, phien_ban,
  muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi (mỗi ô "1" = đã tick, "0" = chưa),
  nguoi_tick (nguoi_tham_gia | nhan_vien), trang_thai (hieu_luc | da_rut), ngay_rut.
  Dòng mẫu: C901,P901,v2,1,1,1,1,1,1,nguoi_tham_gia,hieu_luc,

2. QUY TẮC (chép từ guideline Ô 2, không tự thêm)
- Chỉ dòng source=real mới cần phiếu. Synthetic không có người thật -> không bao giờ cờ.
- consent_id trống -> thieu_phieu. Ghi chú kiểu "đã đồng ý" KHÔNG thay được phiếu.
- consent_id không có trong phieu_dong_y.csv -> phieu_khong_ton_tai.
- person_id của phiếu khác person_id của dòng manifest -> phieu_sai_nguoi.
- Phiếu hợp lệ phải: đủ 6 ô tick = 1; nguoi_tick = nguoi_tham_gia (tự nguyện); trang_thai khác da_rut.
  Vi phạm bất kỳ -> phieu_khong_hop_le, chi_tiet ghi rõ lý do (thiếu tick nào / ai tick / ngày rút).
- Mỗi dòng manifest chỉ một cờ, theo thứ tự trên (thiếu -> không tồn tại -> sai người -> không hợp lệ).

3. KẾT QUẢ RA
- Gọi flag("hoso", <tên file>, "consent_id", <mã quy tắc>, "cao", "Ô 2", <chi_tiet>) cho mỗi dòng lỗi.
  doi_tuong = tên file của manifest; vi_tri = "consent_id".

4. RÀNG BUỘC
- Chỉ thư viện chuẩn; không đọc lại CSV (đã nạp sẵn trong L); không đọc ảnh/video.
- Dưới 40 dòng; strip() các ô trước khi so; không sửa dữ liệu, chỉ báo cờ.
```

## Thử trước khi tin

Lệnh chạy: `python -m unittest tests.test_prompt_ai -v`

### 5 ca SAI cố ý → kỳ vọng 5 cờ

| # | Dòng manifest (giả danh) | Phiếu | Mã kỳ vọng | Kết quả |
|---|---|---|---|---|
| 1 | `s1.mp4, P907, real, consent=""`, ghi chú "đã đồng ý miệng" | — | `thieu_phieu` | ✅ cờ |
| 2 | `s2.mp4, P908, real, C999` | C999 không tồn tại | `phieu_khong_ton_tai` | ✅ cờ |
| 3 | `s3.mp4, P902, real, C901` | C901 là của P901 | `phieu_sai_nguoi` | ✅ cờ |
| 4 | `s4.mp4, P904, real, C904` | C904 `trang_thai=da_rut` | `phieu_khong_hop_le` | ✅ cờ ("đã rút 2026-12-01") |
| 5 | `s5.mp4, P905, real, C905` | C905 `lien_he=0` | `phieu_khong_hop_le` | ✅ cờ ("thiếu tick lien_he") |

### 5 ca ĐÚNG → kỳ vọng 0 cờ

| # | Dòng manifest | Vì sao hợp lệ | Kết quả |
|---|---|---|---|
| 1 | `d1.mp4, P901, real, C901` | phiếu đúng người, đủ tick, còn hiệu lực | ✅ 0 cờ |
| 2 | `d2.mp4, P903, real, C903` | như trên | ✅ 0 cờ |
| 3 | `d3.mp4, P906, real, C906`, ghi chú "GPS tắt" | phiếu hợp lệ; ghi chú không ảnh hưởng | ✅ 0 cờ |
| 4 | `syn_9001.png, synth, consent=""` | synthetic không cần phiếu | ✅ 0 cờ |
| 5 | `syn_9002.png, P902, synth, consent=""` | synthetic có person_id mẫu vẫn không cần phiếu | ✅ 0 cờ |

**Kết quả:** bộ sai ra 5/5 cờ, đúng mã và đúng `vi_tri=consent_id`. Bộ đúng ra 0/5 cờ. Cả 2 test đều qua.

### Thử trên lô thật

| Lô | Trước (checker cơ bản "thiếu phiếu") | Sau quy tắc AI viết |
|---|---|---|
| CAB-L01 (có đáp án) | 22 cờ, 21 cờ nhầm vào dòng synthetic. Bỏ lọt phiếu rút C012 và phiếu thiếu tick C015 | 11 cờ: bắt C012 (6 clip), C015 (4 clip) và `cab_2071`, 0 cờ nhầm. Precision bắt buộc của cả script tăng từ 33% lên 93% |
| CAB-B01 | 56 cờ | 17 cờ: 2 thiếu phiếu, 1 sai người, C021 rút (5 clip), C026 thiếu `rut_lai` (5 clip), C045 do nhân viên tick (4 clip) |

### Chỗ phải sửa và kiểm lại code AI viết
- **Synthetic:** bản checker cơ bản không phân biệt `source`. Đây là nguồn của 21 cờ nhầm, nên prompt phải ghi rõ "synthetic không bao giờ cờ". Thêm ca thử #5 với dòng synthetic có `person_id`, để chắc code không dựa vào `person_id` trống mà lọc theo `source`.
- **Hàm cũ:** phải bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`, đúng như README dặn. Nếu không, mỗi clip thiếu phiếu ra 2 cờ, và cờ nhầm synthetic quay lại.
- **Ca không có đáp án để đối chiếu:** `nguoi_tick=nhan_vien`. Lô CAB-L01 không có phiếu nào như vậy, nên grader không kiểm được nhánh này. Nhóm phải tự kiểm bằng tay:
  - Lọc `phieu_dong_y.csv` của CAB-B01 lấy các dòng khác `nguoi_tham_gia,hieu_luc`, chỉ ra đúng C021 (rút) và C045 (nhân viên tick).
  - Đối chiếu 4 clip của P045 trong manifest.
  - Thêm ca này vào danh sách cần mở rộng bộ thử: một dòng `nguoi_tick=nhan_vien` phải ra `phieu_khong_hop_le`.
- **Bài học từ quy tắc khác (TODO-6):** bản đầu của `thieu_mat_na` do AI viết cờ nhầm 2 ca trên lô luyện:
  - Ảnh 13: hai vai bị che, nên đúng ra là "belt không có căn cứ".
  - Ảnh 3: seat gán lệch, mặt nạ S5 nằm trong box người ghi S4.

  Nhóm chỉ phát hiện được nhờ chạy đáp án lô luyện và mở ảnh. Sau đó thêm hai điều kiện loại trừ và ghi lý do ngay trong code.
