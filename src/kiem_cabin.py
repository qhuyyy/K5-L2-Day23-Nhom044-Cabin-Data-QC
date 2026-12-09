"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"].strip().lower() != "real":
            continue  # synthetic không có người thật -> không cần phiếu
        f, cid, pid = r["file"], r["consent_id"].strip(), r["person_id"].strip()
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật của {pid} không có consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"].strip() != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} là phiếu của {p['person_id']}, clip là của {pid}")
            continue
        loi = []
        thieu = [k for k in O_TICK if p.get(k, "").strip() != "1"]
        if thieu:
            loi.append("thiếu tick " + ",".join(thieu))
        if p["nguoi_tick"].strip() != "nguoi_tham_gia":
            loi.append(f"nguoi_tick={p['nguoi_tick']} (không phải người tham gia tự tick)")
        if p["trang_thai"].strip() == "da_rut":
            loi.append(f"đã rút {p.get('ngay_rut', '')}".strip())
        if loi:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"{cid} ({pid}): " + "; ".join(loi))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    nguon = {r["file"]: r["source"].strip().lower() for r in L["manifest"]}
    nguoi_cua = {r["file"]: r["person_id"].strip() for r in L["manifest"]}

    # a1) synthetic không được nằm ở tập test (tập kiểm chỉ gồm dữ liệu thật)
    for f, split in L["chia_tap"].items():
        if split.strip() == "test" and nguon.get(f) == "synth":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 "ảnh/clip synthetic nằm trong tập test")

    # a2) một người không được có clip ở cả train và test
    tap_cua_nguoi = defaultdict(lambda: defaultdict(list))   # person_id -> split -> [file]
    for f, split in L["chia_tap"].items():
        pid = nguoi_cua.get(f)
        if pid and nguon.get(f) == "real":
            tap_cua_nguoi[pid][split.strip()].append(f)
    for pid, tap in sorted(tap_cua_nguoi.items()):
        if "train" in tap and "test" in tap:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid}: {len(tap['train'])} clip train, {len(tap['test'])} clip test "
                 f"(test: {';'.join(sorted(tap['test']))})")

    # b) ma trận phủ: clip thật theo (phụ kiện, light)
    mt = L["muc_tieu"]
    can = mt["muc_tieu_moi_o"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"].strip().lower() != "real":
            continue
        nguoi = L["nguoi"].get(r["person_id"].strip())
        if nguoi:
            dem[nguoi["phu_kien"].strip(), r["light"].strip()] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[pk, light]
            if n < can:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {light}: {n} clip thật < mục tiêu {can}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # nhãn frame nào chứng minh cho sự kiện nào
    NHAN_SU_KIEN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}

    for clip, frs in L["frames"].items():
        idx = {int(r["frame"]): r for r in frs}

        # c) nhãn frame ngoài tập giá trị (kể cả để trống)
        for nhom, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in frs if r[nhom] not in hop_le]
            for a, b in gop_frame(sai):
                vd = idx[a][nhom] or "(trống)"
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "tb", "DMS",
                     f"{nhom}='{vd}' ngoài {hop_le}")

        # sự kiện của clip: (start, end) đã chuẩn hoá; dòng gõ đảo vẫn tính là có sự kiện
        evs = []
        for e in L["events"].get(clip, []):
            s, t = int(e["start"]), int(e["end"])
            evs.append(dict(row=e["row"], ten=e["event"], s=min(s, t), t=max(s, t), dao=t < s))

        # a) sự kiện -> nhãn frame
        for e in evs:
            if e["dao"] or e["ten"] not in NHAN_SU_KIEN:
                continue  # end < start đã có cờ ở dms_bang_su_kien
            if e["t"] - e["s"] + 1 < SO_FRAME_TOI_THIEU[e["ten"]]:
                continue  # sự kiện quá ngắn đã có cờ su_kien_qua_ngan, không cờ thêm
            nhom, gt = NHAN_SU_KIEN[e["ten"]]
            trong = [idx[f] for f in range(e["s"], e["t"] + 1) if f in idx]
            if not trong:
                continue
            if e["ten"] == "eyes_closed":
                mo = [int(r["frame"]) for r in trong if r["eye"] == "open"]
                for a, b in gop_frame(mo):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed {e['s']}-{e['t']} nhưng eye=open ở {a}-{b}")
            else:
                khop = sum(r[nhom] == gt for r in trong)
                if khop * 2 < len(trong):
                    flag("dms", clip, f"{e['s']}-{e['t']}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {e['ten']} nhưng chỉ {khop}/{len(trong)} frame {nhom}={gt}")

        # b) nhãn frame -> sự kiện
        for ten, (nhom, gt) in NHAN_SU_KIEN.items():
            day = [r[nhom] == gt for r in frs]
            f0 = int(frs[0]["frame"])
            for a, b in runs(day):
                a, b = a + f0, b + f0
                if b - a + 1 < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = max((max(0, min(b, e["t"]) - max(a, e["s"]) + 1) for e in evs if e["ten"] == ten),
                          default=0)
                if phu * 2 < b - a + 1:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{nhom}={gt} liên tục {b-a+1} frame nhưng không có sự kiện {ten} (phủ {phu})")

        # d) hai sự kiện cùng loại chồng nhau
        for i, e1 in enumerate(evs):
            for e2 in evs[i + 1:]:
                if e1["ten"] == e2["ten"] and e1["s"] <= e2["t"] and e2["s"] <= e1["t"]:
                    a, b = max(e1["s"], e2["s"]), min(e1["t"], e2["t"])
                    flag("dms", clip, f"{a}-{b}", "chong_lan", "tb", "DMS",
                         f"dòng {e1['row']} và {e2['row']}: hai sự kiện {e1['ten']} chồng nhau")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    TI_LE, DOAN_MIN = 0.45, 5
    for clip, frs in L["frames"].items():
        ear = {}                                            # frame -> {mat: EAR}
        for r in frs:
            f = int(r["frame"])
            d = diem_dung_duoc(L, clip, f)
            ear[f] = {m: ear_mat(d, m) for m in EAR_DIEM}
        mo = [int(r["frame"]) for r in frs if r["eye"] == "open"]
        thap = set()
        chi_tiet = []
        for m in EAR_DIEM:
            gia_tri = [ear[f][m] for f in mo if ear[f][m] is not None]
            if len(gia_tri) < 10:
                continue
            muc_mo = statistics.median(gia_tri)
            nguong = TI_LE * muc_mo
            day = [r["eye"] == "open" and ear[int(r["frame"])][m] is not None
                   and ear[int(r["frame"])][m] < nguong for r in frs]
            f0 = int(frs[0]["frame"])
            for a, b in runs(day):
                if b - a + 1 >= DOAN_MIN:
                    thap.update(range(a + f0, b + f0 + 1))
                    chi_tiet.append(f"{m} mức mở {muc_mo:.3f}, ngưỡng {nguong:.3f}")
        for a, b in gop_frame(thap):
            ems = [min(v for v in ear[f].values() if v is not None) for f in range(a, b + 1)
                   if any(v is not None for v in ear[f].values())]
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open nhưng EAR thấp (min {min(ems):.3f}); {'; '.join(sorted(set(chi_tiet)))}"
                 " -> mở video: nhãn sai hay điểm sai?")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(lambda: defaultdict(list))     # (clip, quy_tac) -> chi_tiet -> [frame]

    def tb_x(diem, ids):
        xs = [diem[p] for p in ids if p in diem]
        return sum(xs) / len(xs) if xs else None

    for (clip, frame), rows in L["diem"].items():
        theo_group = defaultdict(list)
        for r in rows:
            theo_group[r["group"]].append(r)
        for g, rs in theo_group.items():
            ids = Counter(int(r["point_id"]) for r in rs)
            # Point ID lặp
            lap = sorted(p for p, n in ids.items() if n > 1)
            if lap:
                loi[clip, "trung_point_id"][f"{g}: Point ID lặp {lap}"].append(frame)
            # skeleton thiếu hẳn
            for sk, ps in SKELETON.items():
                if not any(p in ids for p in ps):
                    loi[clip, "thieu_skeleton"][f"{g}: thiếu skeleton {sk}"].append(frame)
            # vừa Occluded vừa Outside
            oo = sorted({int(r["point_id"]) for r in rs if r["occluded"] == "1" and r["outside"] == "1"})
            if oo:
                loi[clip, "occ_va_out"][f"{g}: điểm {oo} vừa occluded vừa outside"].append(frame)
            # trái/phải theo ảnh: chỉ dùng điểm có toạ độ, không Outside
            x = {int(r["point_id"]): float(r["x"]) for r in rs if r["x"] != "" and r["outside"] == "0"}
            dao = []
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                xt, xp = tb_x(x, SKELETON[trai]), tb_x(x, SKELETON[phai])
                if xt is not None and xp is not None and xt >= xp:
                    dao.append(f"{trai}/{phai}")
            if dao:
                loi[clip, "dao_trai_phai"][f"{g}: đảo " + ", ".join(dao) + " (trái/phải theo ảnh)"].append(frame)

    for (clip, quy_tac), theo_ct in sorted(loi.items()):
        frames_all = sorted({f for fs in theo_ct.values() for f in fs})
        for a, b in gop_frame(frames_all):
            ct = sorted(c for c, fs in theo_ct.items() if any(a <= f <= b for f in fs))
            flag("dms", clip, f"{a}-{b}", quy_tac, "cao", "Bài 3", "; ".join(ct))

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def ve(a, wh):
        m = Image.new("1", wh, 0)
        d = ImageDraw.Draw(m)
        for poly in a.get("segmentation") or []:
            if len(poly) >= 6:
                d.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)], fill=1)
        return np.array(m, dtype=bool)

    for img, anns in sorted(L["anh"].items()):
        wh = kich_thuoc.get(img, (1280, 800))
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        mask = {a["id"]: ve(a, wh) for a in day}
        cheo_theo_ghe = defaultdict(list)
        for a in day:
            if a.get("attributes", {}).get("part") == "diagonal":
                cheo_theo_ghe[a["attributes"].get("seat")].append(a)

        ghe_co_nguoi = {p.get("attributes", {}).get("seat") for p in nguoi}

        def mat_na_mo_coi_trong_box(p):
            """Mặt nạ dây chéo của ghế không có ai mà tâm nằm trong box người -> seat gán lệch, không phải thiếu mặt nạ."""
            x, y, w, h = p["bbox"]
            for s, ms in cheo_theo_ghe.items():
                if s in ghe_co_nguoi:
                    continue
                for m in ms:
                    mx, my, mw, mh = m["bbox"]
                    if x <= mx + mw / 2 <= x + w and y <= my + mh / 2 <= y + h:
                        return True
            return False

        for p in nguoi:
            at = p.get("attributes", {})
            seat = at.get("seat")
            pts = L["pose"].get(p["id"], {})
            vai_thay = any(k in pts and pts[k]["occluded"] == "0" and pts[k]["outside"] == "0" for k in (6, 7))
            # a) thắt dây mà không có mặt nạ dây chéo cùng ghế.
            #    Bỏ qua khi hai vai đều bị che (không thấy dây -> không vẽ được mặt nạ; nghi belt thiếu căn cứ)
            #    và khi có mặt nạ "mồ côi" trong box người (nghi seat gán lệch).
            if at.get("belt") == "fastened" and not cheo_theo_ghe.get(seat) \
                    and vai_thay and not mat_na_mo_coi_trong_box(p):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{seat} belt=fastened nhưng không có mặt nạ part=diagonal")
            # b) cổ tay Visible nằm trong mặt nạ dây chéo cùng ghế
            for m in cheo_theo_ghe.get(seat, []):
                trong = []
                for k in (10, 11):
                    r = pts.get(k)
                    if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                        continue
                    x, y = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= y < wh[1] and 0 <= x < wh[0] and mask[m["id"]][y, x]:
                        trong.append(k)
                if trong:
                    flag("oms", img, f"ann={m['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ dây chéo {seat} phủ cổ tay Visible (điểm {trong}): chỉ tô pixel dây nhìn thấy")

        # c) hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        for i, a in enumerate(day):
            for b in day[i + 1:]:
                ma, mb = mask[a["id"]], mask[b["id"]]
                nho = min(ma.sum(), mb.sum())
                if nho == 0:
                    continue
                giao = np.logical_and(ma, mb).sum()
                if giao > 0.3 * nho:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"mặt nạ {a['attributes'].get('part')}/{a['attributes'].get('seat')} và "
                         f"{b['attributes'].get('part')}/{b['attributes'].get('seat')} trùng {giao / nho:.0%} mặt nạ nhỏ")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in sorted(L["anh"].items()):
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            aid, at = a["id"], a.get("attributes", {})
            vt = f"ann={aid}"
            pts = L["pose"].get(aid)
            if not pts:
                flag("oms", img, vt, "thieu_pose", "cao", "Bài 4",
                     f"person {at.get('seat', '?')} không có skeleton pose")
                continue
            # vừa Occluded vừa Outside
            oo = sorted(p for p, r in pts.items() if r["occluded"] == "1" and r["outside"] == "1")
            if oo:
                flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4",
                     f"điểm {oo} vừa occluded vừa outside")
            # Visible = có toạ độ, không che, không ngoài ảnh
            vis = {p: (float(r["x"]), float(r["y"])) for p, r in pts.items()
                   if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"}
            scope = {r.get("scope", "").strip() for r in pts.values()} - {""}
            if len(vis) < NGUONG_POSE_VISIBLE and any(p in vis for p in MOC_DAU) \
                    and "UNCERTAIN_SCOPE" not in scope:
                flag("oms", img, vt, "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(vis)}/17 điểm Visible mà scope không phải UNCERTAIN_SCOPE")
            # trái/phải theo ảnh: L (số lẻ) nằm bên trái ảnh -> x nhỏ hơn. Chỉ vai và hông.
            dao = [f"{l}/{r}" for r, l in ((6, 7), (12, 13))
                   if l in vis and r in vis and vis[l][0] >= vis[r][0]]
            if dao:
                flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4",
                     f"đảo L/R ở cặp {', '.join(dao)}: điểm lẻ (L) phải nằm bên trái ảnh")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
