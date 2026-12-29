# -*- coding: utf-8 -*-
"""Tao file duong_ke.add.xml: vach vang giua duong 2 chieu va net dut trang giua cac lan cung chieu.
Vach bam theo hinh dang cong cua lan duong (khong noi thang dau-cuoi)."""
import os, sys, math
if "SUMO_HOME" in os.environ:
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
import sumolib

VACH = 0.15          # be rong vach (m)
DUT, HO = 3.0, 4.0   # net dut: 3 m ve, 4 m ho
THU_MUC = os.path.dirname(os.path.abspath(__file__))


def doi_trai(hinh, k):
    """Dich ca duong gap khuc sang ben trai (theo huong di) mot khoang k."""
    kq = []
    for i, p in enumerate(hinh):
        a = hinh[max(i - 1, 0)]; b = hinh[min(i + 1, len(hinh) - 1)]
        d = math.dist(a, b) or 1.0
        tx, ty = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        kq.append((p[0] - ty * k, p[1] + tx * k))
    return kq


def cat_doan(hinh, s0, s1):
    """Lay phan duong gap khuc tu khoang cach s0 den s1 (m) tinh tu dau."""
    kq, s = [], 0.0
    for a, b in zip(hinh, hinh[1:]):
        L = math.dist(a, b)
        if L == 0:
            continue
        for t in (s0, s1):
            pass
        u0, u1 = max(s0, s), min(s1, s + L)
        if u0 < u1:
            for u in (u0, u1):
                r = (u - s) / L
                q = (a[0] + r * (b[0] - a[0]), a[1] + r * (b[1] - a[1]))
                if not kq or math.dist(kq[-1], q) > 0.01:
                    kq.append(q)
        s += L
    return kq


def chuoi(hinh):
    return " ".join("%.2f,%.2f" % p for p in hinh)


net = sumolib.net.readNet(os.path.join(THU_MUC, [f for f in os.listdir(THU_MUC) if f.endswith(".net.xml")][0]))
L = ['<?xml version="1.0" encoding="UTF-8"?>', '<additional>']
da_ve = set(); n = 0
for canh in net.getEdges():
    if canh.getFunction() == "internal":
        continue
    lan = canh.getLanes()
    for i in range(len(lan) - 1):
        bien = doi_trai(lan[i].getShape(), lan[i].getWidth() / 2)
        tong = sum(math.dist(a, b) for a, b in zip(bien, bien[1:]))
        s = 2.0
        while s + DUT < tong - 2.0:
            L.append(f'    <poly id="dut_{n}" color="255,255,255" fill="0" lineWidth="{VACH}" layer="5" shape="{chuoi(cat_doan(bien, s, s + DUT))}"/>')
            n += 1; s += DUT + HO
    cap = frozenset((canh.getFromNode().getID(), canh.getToNode().getID()))
    if cap in da_ve:
        continue
    da_ve.add(cap)
    trai = lan[-1]
    bien = doi_trai(trai.getShape(), trai.getWidth() / 2)
    L.append(f'    <poly id="vang_{canh.getID()}" color="250,190,20" fill="0" lineWidth="{VACH*2}" layer="5" shape="{chuoi(bien)}"/>')
L.append('</additional>')
open(os.path.join(THU_MUC, "duong_ke.add.xml"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("Da tao duong_ke.add.xml:", n, "net dut,", len(da_ve), "vach vang")
