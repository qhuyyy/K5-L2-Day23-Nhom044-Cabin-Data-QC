"""Bộ thử cho quy tắc nhờ AI viết (ket-qua/prompt_ai.md): TODO-1 kiểm phiếu đồng ý.

5 dòng SAI cố ý -> phải ra đúng 5 cờ, đúng mã; 5 dòng ĐÚNG -> 0 cờ.
Chạy: python -m unittest tests.test_prompt_ai -v
Dữ liệu giả danh hoá hoàn toàn (P9xx, C9xx), không lấy từ lô thật.
"""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc

TICK = dict(muc_dich="1", du_lieu="1", thoi_han="1", rut_lai="1", lien_he="1", don_vi="1")


def phieu(cid, pid, **kw):
    mac_dinh = dict(nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc", ngay_rut="")
    return {cid: dict(consent_id=cid, person_id=pid, **{**TICK, **mac_dinh, **kw})}


def dong(file, pid, source, cid, ghi_chu=""):
    return dict(file=file, person_id=pid, source=source, consent_id=cid, ghi_chu=ghi_chu)


PHIEU = {}
for p in (phieu("C901", "P901"), phieu("C902", "P902"), phieu("C903", "P903"),
          phieu("C904", "P904", trang_thai="da_rut", ngay_rut="2026-12-01"),
          phieu("C905", "P905", lien_he="0"), phieu("C906", "P906")):
    PHIEU.update(p)

SAI = [  # (dòng manifest, mã quy tắc kỳ vọng)
    (dong("s1.mp4", "P907", "real", "", "đã đồng ý miệng"), "thieu_phieu"),
    (dong("s2.mp4", "P908", "real", "C999"), "phieu_khong_ton_tai"),
    (dong("s3.mp4", "P902", "real", "C901"), "phieu_sai_nguoi"),
    (dong("s4.mp4", "P904", "real", "C904"), "phieu_khong_hop_le"),
    (dong("s5.mp4", "P905", "real", "C905"), "phieu_khong_hop_le"),
]
DUNG = [
    dong("d1.mp4", "P901", "real", "C901"),
    dong("d2.mp4", "P903", "real", "C903"),
    dong("d3.mp4", "P906", "real", "C906", "GPS tắt"),
    dong("syn_9001.png", "", "synth", ""),          # synthetic không cần phiếu
    dong("syn_9002.png", "P902", "synth", ""),      # synthetic có person_id mẫu vẫn không cần phiếu
]


def chay(manifest):
    with patch.object(qc, "FLAGS", []):
        qc.todo1_hoso_phieu({"manifest": manifest, "phieu": PHIEU})
        return list(qc.FLAGS)


class PromptAiTest(unittest.TestCase):
    def test_5_dong_sai_ra_du_5_co_dung_ma(self):
        co = chay([d for d, _ in SAI])
        self.assertEqual(len(co), 5)
        self.assertEqual([(c["doi_tuong"], c["quy_tac"]) for c in co],
                         [(d["file"], ma) for d, ma in SAI])
        self.assertTrue(all(c["vi_tri"] == "consent_id" for c in co))

    def test_5_dong_dung_ra_0_co(self):
        self.assertEqual(chay(DUNG), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
