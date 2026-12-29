# -*- coding: utf-8 -*-
"""Buoc 2 + Buoc 5: tinh bang thong xanh 2 chieu, tim offset toi uu (phuong an C),
ve bieu do khong gian - thoi gian. Tuyen Xo Viet Nghe Tinh: A Phan Van Han, B Nguyen Van Lac,
C Hang Xanh, D Bach Dang."""
import itertools, json, math
import numpy as np

NUT = ["A", "B", "C", "D"]
TEN = {"A": "Phan Văn Hân", "B": "Nguyễn Văn Lạc", "C": "Hàng Xanh", "D": "Bạch Đằng"}
X = {"A": 0, "B": 404, "C": 1097, "D": 1247}   # vi tri nut theo tim duong (m)
V = 40 / 3.6                                    # toc do thiet ke (m/s)
CK = 90                                         # chu ky (s)
G = 45                                          # xanh co hieu truc chinh = 42 xanh + 3 vang (s)


def bang_thong(off, chieu):
    """Bang thong xanh (s) cua 1 chieu. chieu='len' (A->D) hoac 'xuong' (D->A).
    Doi cua so xanh cua moi nut ve thoi diem xe di qua nut dau tuyen, roi lay phan giao."""
    goc = "A" if chieu == "len" else "D"
    t = np.arange(0, CK, 0.1)                   # thoi diem xe qua nut dau (trong 1 chu ky)
    ok = np.ones_like(t, dtype=bool)
    for n in NUT:
        tre = abs(X[n] - X[goc]) / V            # thoi gian chay toi nut n
        pha = (t + tre - off[n]) % CK           # vi tri trong chu ky cua den n khi xe toi
        ok &= pha < G
    # ok la vong tron: tim doan lien tiep dai nhat
    if ok.all():
        return CK, 0.0
    k = np.argmin(ok)                           # xoay de bat dau tu 1 diem do
    r = np.roll(ok, -k); best = cur = 0; bat_dau = 0; bd = 0
    for i, v in enumerate(r):
        if v:
            if cur == 0: bd = i
            cur += 1
            if cur > best: best, bat_dau = cur, bd
        else:
            cur = 0
    return round(best * 0.1, 1), ((bat_dau + k) * 0.1) % CK


def danh_gia(off):
    bl, tl = bang_thong(off, "len"); bx, tx = bang_thong(off, "xuong")
    return {"BW_len": bl, "BW_xuong": bx, "BE_len": round(bl / CK * 100), "BE_xuong": round(bx / CK * 100),
            "t_len": tl, "t_xuong": tx}


if __name__ == "__main__":
    PA = {"A_khong_phoi_hop": {n: 0 for n in NUT},
          "B_song_xanh_1_chieu": {n: round(X[n] / V) for n in NUT}}
    # Phuong an C: duyet moi bo offset (buoc 1 s) cho B, C, D; A = 0.
    # Muc tieu: chieu kem nhat co bang thong lon nhat (can bang 2 chieu); neu bang nhau, lay tong lon hon.
    # Tinh nhanh bang mang: moi cua so xanh dai 45 s <= nua chu ky nen phan giao la 1 doan lien,
    # bang thong = so diem thoi gian thoa man x buoc thoi gian.
    buoc = 0.5
    t = np.arange(0, CK, buoc)
    o = np.arange(CK)
    OB, OC, OD = np.meshgrid(o, o, o, indexing="ij")
    def bw(goc):
        ok = np.ones(OB.shape + t.shape, dtype=bool)
        for n, On in (("A", np.zeros_like(OB)), ("B", OB), ("C", OC), ("D", OD)):
            tre = abs(X[n] - X[goc]) / V
            ok &= ((t + tre - On[..., None]) % CK) < G
        return ok.sum(-1) * buoc
    BL, BX = bw("A"), bw("D")
    diem = np.minimum(BL, BX) * 1000 + (BL + BX)   # uu tien chieu kem nhat, roi den tong
    idx = np.argsort(diem.ravel())[::-1][:200]
    kq = [(float(BL.ravel()[i] + BX.ravel()[i]), float(min(BL.ravel()[i], BX.ravel()[i])),
           int(OB.ravel()[i]), int(OC.ravel()[i]), int(OD.ravel()[i])) for i in idx]
    json.dump([list(map(float, k)) for k in kq[:40]], open("ung_vien_C.json", "w"))
    # duong bien Pareto: voi moi muc bang thong chieu len, chieu xuong lon nhat la bao nhieu
    par = {}
    for a, b in zip(BL.ravel(), BX.ravel()):
        par[a] = max(par.get(a, 0), b)
    json.dump(sorted((float(a), float(b)) for a, b in par.items()), open("pareto.json", "w"))
    print("Top ung vien C (tong BW, BW chieu kem, offB, offC, offD):")
    for k in kq[:10]: print(" ", k)
    for ten, off in PA.items():
        print(ten, off, danh_gia(off))
