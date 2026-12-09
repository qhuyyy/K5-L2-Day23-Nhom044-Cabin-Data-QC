# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm 044 (tổng hợp: Lê Ngọc Dũng)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Report: `ket-qua/report_CAB-B01.csv`, sinh bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` (65 cờ).
Trên lô luyện CAB-L01, script đạt precision 100% và recall 100% (26/26) ở phần bắt buộc. Phần điểm cộng đạt recall 5/5, precision 71%.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 110 người, 354 dòng chia tập, 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip, 2 880 frame, 11 sự kiện, 143 695 điểm Bài 3 | 21 | 13 |
| OMS (Bài 1, 2, 4) | 40 ảnh, 264 nhãn (97 person, 10 child_seat, 7 item, 150 mặt nạ dây), 1 632 điểm pose | 15 | 10 |

Các quy tắc chạy (mã theo `docs/ma-quy-tac.md`):
- **Hồ sơ:**
  - Phiếu đồng ý, chỉ xét clip `source=real`: thiếu phiếu, mã không tồn tại, phiếu sai người, phiếu không hợp lệ (rút, thiếu tick, không tự tick).
  - Chia tập: synthetic trong test, một người ở cả train và test.
  - Ma trận phủ: đếm clip thật theo (phụ kiện, light).
  - Danh tính: tên dạng `Ho_Ten` và dạng chữ thường `ho.ten`, toạ độ có hoặc không có chữ GPS, biển số. Chữ "GPS tắt" không có toạ độ thì không bị cờ.
- **DMS:**
  - Bảng sự kiện: end < start, sự kiện quá ngắn.
  - Đối chiếu hai chiều giữa sự kiện và nhãn frame, giá trị ngoài tập cho phép, sự kiện chồng nhau.
  - EAR với ngưỡng riêng từng clip và từng mắt (45% trung vị EAR lúc mở), MAR > 0,5, số sự kiện so với kịch bản.
  - Cấu trúc Bài 3: trùng ID, thiếu skeleton, vừa Occluded vừa Outside, đảo trái/phải. Vị trí Bài 3: điểm ngoài hộp mặt, nhảy điểm.
- **OMS:**
  - Bài 1: trùng ghế, trẻ ở ghế lái, thiếu thuộc tính, seat theo hông, belt thiếu căn cứ, ghế trẻ em lệch hoặc có trẻ chưa gán nhãn (đo độ lệch pixel trong ghế).
  - Bài 2: thiếu mặt nạ dây chéo, mặt nạ phủ tay, mặt nạ trùng.
  - Bài 4: thiếu pose, vừa Occluded vừa Outside, thiếu scope, đảo L/R ở vai và hông.

## 2. Người xem gì
- **Đã xem cả 65/65 cờ**, ghi thành 44 issue trong `ket-qua/issue_list.csv`. Ảnh cắt nằm trong `ket-qua/issue/`. Lô nhỏ nên nhóm xem hết, không chỉ một mẫu:
  - **15/15 cờ OMS** (10 cờ mức cao và 5 cờ mức tb): mở ảnh bằng `xem.py oms`, cả 14 ảnh bị cờ đều có ảnh cắt.
  - **21/21 cờ DMS**: mở frame bằng `xem.py dms` hoặc biểu đồ `xem.py ear` cho 7 clip. Cờ chỉ có dữ liệu bảng (`events.csv`, `frames.csv`) thì đối chiếu bảng.
  - **29/29 cờ hồ sơ**: đối chiếu theo khoá dòng trong `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`. 14 cờ phiếu báo theo từng clip, gom lại theo mã phiếu (C021, C026, C045). 3 cờ synthetic gom một dòng, 3 ô ma trận gom một dòng.
- **Kết quả: 65 cờ đều trỏ tới lỗi thật, 0 cờ hợp lệ, precision ước lượng ≈ 100%** (tính theo số cờ đã xem).
  - Ca cần phân biệt kỹ nhất là `cab_1003 154-171` (I-021). Cờ `ear_vs_nhan` đúng là có vấn đề, nhưng **cần sửa ở điểm chứ không ở nhãn**. Chỉ `mattrai` có EAR thấp, `matphai` bình thường, và frame 160 có vết lóa trên tròng kính trái. Vì vậy giữ `eye=open` và sửa điểm mí.
  - Bốn cờ là cùng một lỗi nhìn từ hai quy tắc, đã ghi chú "cùng gốc" trong issue list:
    - I-015 và I-016: sự kiện ngáp đặt lệch.
    - I-022: `ear_vs_nhan` và `su_kien_vs_frame` cùng ở đoạn 92-109.
    - I-011: `ghe_tre_lech` và `seat_theo_hong` cùng ở ann=107.
  - Ba cờ `lech_kich_ban` là hệ quả của I-020, I-024 và I-028.
- **Mẫu kiểm tay ngoài cờ:**
  - Mở 4 ảnh OMS không bị cờ: 6, 10, 25, 39. Ảnh 6 chỉ có vật S4. Ảnh 10 có ghế trẻ em trống, hợp lệ. Ảnh 25 và 39 có trẻ trong ghế trẻ em kèm `can_review=true`, hợp lệ.
  - Xem biểu đồ EAR/MAR của 4 trên 8 clip, ngoài các đoạn bị cờ.
  - Kết quả **0 lỗi trong 8 mục**. Ước lượng lỗi lọt thấp với những loại lỗi script có quy tắc, nhưng mẫu nhỏ nên chưa đủ để kết luận cho các loại lỗi ở mục 3.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Box person hoặc child_seat lỏng, chặt hoặc lệch. Không có quy tắc IoU hay độ khít.
  - Người hoặc vật hoàn toàn không có nhãn. Script chỉ bắt được trẻ trong ghế trẻ em, nhờ đo độ lệch pixel.
  - Mặt nạ dây vẽ sai hình nhưng không phủ cổ tay.
  - Nhãn `head`/`gaze` sai, vì chưa có quy tắc nào dùng tư thế đầu.
  - Đảo L/R ở cổ tay và cổ chân, vì cố ý không kiểm để tránh cờ nhầm ca khoanh tay.
  - Sự kiện đúng loại nhưng biên start/end lệch dưới một nửa đoạn.
- **Quy tắc có thể báo nhầm:**
  - `thu_tu_doc` đã tắt ở frame `head=up` (kịch bản DMS-06 dùng camera táp-lô).
  - `ghe_tre_khong_tre` dựa trên ngưỡng độ lệch pixel 15. Ghế trống có độ lệch khoảng 3, ghế có trẻ khoảng 28–32. Nếu ảnh thật có hoa văn trên ghế thì phải hiệu chỉnh lại ngưỡng.
  - `lech_kich_ban` luôn trùng gốc với cờ sự kiện khác. Nên giữ ở mức tb, chỉ dùng để giải thích.
- **Ma trận phủ có thể còn thiếu nhiều hơn báo cáo:** hiện vẫn đếm cả các clip mang phiếu đã rút hoặc phiếu không hợp lệ (P021, P026, P045). Sau khi loại các clip đó, cần đếm lại ô khẩu trang × hầm (8/10).

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định: Rework.** Trả lô về để sửa nhãn. Trong thời gian đó cách ly 19 clip có vấn đề hồ sơ, không chuyển cho team model.
- **Lý do (dẫn mã issue):**
  - **Pháp lý và đồng ý (chặn Release):**
    - P021 đã rút đồng ý nhưng 5 clip vẫn trong manifest (I-033), phải xoá.
    - 2 clip thật không có phiếu (I-031, I-032).
    - Phiếu C026 thiếu tick `rut_lai` (I-034), phiếu C045 do nhân viên tick (I-035), clip `cab_2094` mang phiếu của người khác (I-036).
    - Lộ tên, toạ độ và biển số (I-040 đến I-044).
  - **Chia tập:** synthetic nằm trong test (I-037) và P002 rò giữa train/test (I-038) làm sai kết quả đánh giá model.
  - **Nhãn:**
    - Cả 8/8 clip DMS đều có lỗi: sự kiện lệch, thiếu hoặc chồng (I-015, I-020, I-024, I-028), nhãn mắt và miệng sai (I-022, I-030), điểm Bài 3 sai (I-017, I-019, I-021, I-025 đến I-027, I-029).
    - 14/40 ảnh OMS có lỗi, tức 35% (I-001 đến I-014). Trong đó có lỗi an toàn: trẻ ở ghế lái (I-002), trẻ chưa gán nhãn (I-013).
    - Tỉ lệ lỗi này quá cao để chỉ sửa vài dòng rồi Release. Lỗi lại sửa được bằng cách gán nhãn lại, nên chọn Rework thay vì loại bỏ lô.
  - **Độ phủ:** ma trận thiếu 3 ô khẩu trang (I-039). Phải thu thêm, không sửa được bằng gán nhãn lại.
- **Việc phải xong trước khi gửi khách:**
  1. Xoá 5 clip của P021. Tạm giữ các clip của P026, P035, P039, P045 và `cab_2094` cho tới khi có phiếu hợp lệ.
  2. Đổi tên 2 file có tên thật. Xoá toạ độ và biển số trong ghi chú.
  3. Chuyển syn_0001 đến syn_0003 về train. Đưa mọi clip của P002 về một tập.
  4. Annotator sửa 30 issue DMS/OMS theo cột `viec_can_lam`.
  5. Chạy lại `kiem_cabin.py`: cờ mức cao phải bằng 0, hoặc chỉ còn cờ đã ghi lý do hợp lệ. Mở lại mẫu 20 cờ hoặc ảnh để xác nhận.
  6. Thu thêm clip khẩu trang × nắng gắt (10), × đêm IR (3), × hầm (2 trở lên). Đếm lại ma trận sau khi loại các clip mất phiếu.
