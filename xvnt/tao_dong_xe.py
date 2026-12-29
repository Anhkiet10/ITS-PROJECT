# -*- coding: utf-8 -*-
"""Buoc 4: tao file dong xe cho 4 kich ban. Don vi: xe con quy doi / gio (chi mo phong o to)."""
# Kha nang thong hanh DO TRONG MO HINH (cho xe vao qua tai, dem xe ra): len ~1510, ve ~1370 xe/h.
# Muc tai giu theo % da thong nhat: ~33%, ~55%, ~76%/47% (lech chieu), ~91-93% (gan qua tai).
KICH_BAN = {   # ten: (len Bach Dang A->D, ve Phan Van Han D->A)
    "kb1_thap_diem": (500, 500),
    "kb2_trung_binh": (800, 800),
    "kb3_cao_diem_chieu": (1150, 650),
    "kb4_gan_qua_tai": (1400, 1250),
}
# duong ngang (xe/gio moi huong). Duong ngang mot phia (B, D): chia doi ra 2 chieu truc chinh
NGANG = [("A1_in", "A2_out", 150), ("A2_in", "A1_out", 150),          # Phan Van Han
         ("B1_in", "DE", 75), ("B1_in", "AW", 75),                    # Nguyen Van Lac
         ("C1_in", "C2_out", 400), ("C2_in", "C1_out", 400),          # Dien Bien Phu
         ("D1_in", "DE", 150), ("D1_in", "AW", 150)]                  # Bach Dang
THOI_GIAN = 3900   # 65 phut: 5 phut dau de lam day duong (bo khi tinh ket qua)


def tao(ten, len_, xuong, hinh=False, file=None):
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<!-- Kich ban {ten}: len Bach Dang {len_} xe/h, ve Phan Van Han {xuong} xe/h (xe con quy doi) -->', '<routes>']
    for t, f in (("oto_AD", "xe_cam.png"), ("oto_DA", "xe_xanhduong.png"), ("oto_ngang", "xe_hong.png")):
        hinh_ = f' color="white" imgFile="{f}"' if hinh else ""
        L.append(f'    <vType id="{t}" length="4.5" width="1.8" maxSpeed="11.11" accel="2.6" decel="4.5" sigma="0.5"{hinh_}/>')
    L.append(f'    <flow id="di_AD" type="oto_AD" begin="0" end="{THOI_GIAN}" vehsPerHour="{len_}" from="WA" to="DE" departLane="best" departSpeed="max"/>')
    L.append(f'    <flow id="ve_DA" type="oto_DA" begin="0" end="{THOI_GIAN}" vehsPerHour="{xuong}" from="ED" to="AW" departLane="best" departSpeed="max"/>')
    for i, (a, b, v) in enumerate(NGANG):
        L.append(f'    <flow id="ngang_{a[:2]}_{i}" type="oto_ngang" begin="0" end="{THOI_GIAN}" vehsPerHour="{v}" from="{a}" to="{b}" departLane="best" departSpeed="max"/>')
    L.append('</routes>')
    open(file or f"xe_{ten}.rou.xml", "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    for ten, (a, b) in KICH_BAN.items():
        tao(ten, a, b); tao(ten, a, b, hinh=True, file=f"xe_hinh_{ten}.rou.xml")
    print("Da tao", len(KICH_BAN), "kich ban")
