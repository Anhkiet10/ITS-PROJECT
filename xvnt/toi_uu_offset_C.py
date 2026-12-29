# -*- coding: utf-8 -*-
"""Buoc 5 - Phuong an C: tim bo offset (A = 0; B, C, D) cho TONG thoi gian cho cua moi xe nho nhat,
bang cach chay SUMO (khong giao dien). Thu lan luot tung nut, buoc 10 -> 5 -> 2 -> 1 s, xuat phat tu nhieu diem.
Cach dung:  python toi_uu_offset_C.py xe_kb2_trung_binh.rou.xml"""
import os, re, sys, subprocess, json, xml.etree.ElementTree as ET
THU_MUC = os.path.dirname(os.path.abspath(__file__))
os.chdir(THU_MUC)
MAU = open("den_A_khong_phoi_hop.add.xml", encoding="utf-8").read()
BO_DAU = 300   # bo 5 phut dau
cache = {}


def ghi_den(off, file, ten="X", ghi_chu=None):
    s = MAU.replace("A_khong_phoi_hop", ten)
    if ghi_chu:
        s = re.sub(r"<!--.*?-->", f"<!-- {ghi_chu} -->", s, count=1)
    for k, v in off.items():
        s = re.sub(rf'(<tlLogic id="{k}" type="static" programID="{ten}" offset=")[^"]*', rf"\g<1>{v}", s)
    open(file, "w", encoding="utf-8").write(s)


def tong_cho(xe, off, seeds=(1,)):
    key = (xe, off["B"], off["C"], off["D"], seeds)
    if key in cache:
        return cache[key]
    tam, kq = "_tam_C.add.xml", "_tam_C.xml"
    ghi_den(off, tam)
    tong = 0.0
    for sd in seeds:
        subprocess.run(["sumo", "-n", "xvnt.net.xml", "-r", xe, "-a", tam, "--tripinfo-output", kq,
                        "--no-step-log", "--no-warnings", "--end", "3900", "--seed", str(sd)], check=True)
        tong += sum(float(t.get("waitingTime")) + float(t.get("departDelay"))
                    for t in ET.parse(kq).getroot() if float(t.get("depart")) >= BO_DAU) / len(seeds)
    for f in (tam, kq):
        os.remove(f)
    cache[key] = tong
    return tong


def leo_doi(xe, off):
    best = tong_cho(xe, off)
    for buoc in (10, 5, 2, 1):
        doi = True
        while doi:
            doi = False
            for n in "BCD":
                for d in (-buoc, buoc):
                    thu = dict(off); thu[n] = (off[n] + d) % 90
                    v = tong_cho(xe, thu)
                    if v < best - 1e-6:
                        best, off, doi = v, thu, True
    return off, best


def toi_uu(xe):
    xuat_phat = [{"A": 0, "B": 0, "C": 0, "D": 0}, {"A": 0, "B": 36, "C": 9, "D": 22},
                 {"A": 0, "B": 53, "C": 81, "D": 68}, {"A": 0, "B": 44, "C": 40, "D": 51}]
    kq = sorted((leo_doi(xe, x)[::-1] for x in xuat_phat), key=lambda z: z[0])
    chot = sorted(((tong_cho(xe, o, (1, 2, 3)), o) for _, o in kq[:2]), key=lambda z: z[0])
    return chot[0][1]


if __name__ == "__main__":
    xe = sys.argv[1] if len(sys.argv) > 1 else "xe_tam.rou.xml"
    off = toi_uu(xe)
    print("Offset C cho", xe, ":", off)
    json.dump(off, open("offset_C_" + os.path.basename(xe).replace(".rou.xml", "") + ".json", "w"))
