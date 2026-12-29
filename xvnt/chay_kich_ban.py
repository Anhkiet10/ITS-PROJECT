# -*- coding: utf-8 -*-
"""Buoc 6: chay 4 kich ban x 3 phuong an x 5 lan (seed 11-15), bo 5 phut dau, ghi bang ket qua."""
import json, os, subprocess, xml.etree.ElementTree as ET
import toi_uu_offset_C as T
from tao_dong_xe import KICH_BAN
SEEDS = range(11, 16)
BO_DAU = 300
offC = json.load(open("offset_C_4_kich_ban.json"))
PA = {"A": {k: 0 for k in "ABCD"}, "B": {"A": 0, "B": 36, "C": 99, "D": 112}}
NHOM = {"di_AD": "Lên Bạch Đằng", "ve_DA": "Về Phan Văn Hân", "ngang": "Đường ngang"}
kq = {}
for kb in KICH_BAN:
    for pa in "ABC":
        off = offC[kb] if pa == "C" else PA[pa]
        T.ghi_den(off, "_den.add.xml")
        acc = {g: [0.0] * 5 for g in NHOM}
        for sd in SEEDS:
            subprocess.run(["sumo", "-n", "xvnt.net.xml", "-r", f"xe_{kb}.rou.xml", "-a", "_den.add.xml",
                            "--tripinfo-output", "_kq.xml", "--no-step-log", "--no-warnings", "--end", "3900",
                            "--seed", str(sd)], check=True)
            r = [t for t in ET.parse("_kq.xml").getroot() if float(t.get("depart")) >= BO_DAU]
            for g in NHOM:
                ts = [t for t in r if t.get("id").startswith(g)]
                n = len(ts)
                acc[g][0] += sum(float(t.get("duration")) for t in ts) / n / len(SEEDS)
                acc[g][1] += sum(int(t.get("waitingCount")) for t in ts) / n / len(SEEDS)
                acc[g][2] += sum(float(t.get("waitingTime")) for t in ts) / n / len(SEEDS)
                acc[g][3] += sum(float(t.get("departDelay")) for t in ts) / n / len(SEEDS)
                acc[g][4] += n / len(SEEDS)
        kq[f"{kb}|{pa}"] = {"offset": off, "ket_qua": acc}
        print(kb, pa, off, {g: [round(v, 2) for v in a] for g, a in acc.items()}, flush=True)
for f in ("_den.add.xml", "_kq.xml"):
    os.remove(f)
json.dump(kq, open("ket_qua_4_kich_ban.json", "w"), ensure_ascii=False, indent=1)
L = ["Kich ban,Phuong an,Offset A/B/C/D,Nhom xe,Thoi gian di TB (s),So lan dung TB,Thoi gian cho TB (s),Cho vao duong TB (s),So xe (TB/lan)"]
for k, v in kq.items():
    kb, pa = k.split("|"); o = "/".join(str(v["offset"][x]) for x in "ABCD")
    for g, a in v["ket_qua"].items():
        L.append(f"{kb},{pa},{o},{NHOM[g]},{a[0]:.0f},{a[1]:.2f},{a[2]:.1f},{a[3]:.1f},{a[4]:.0f}")
open("ket_qua_4_kich_ban.csv", "w", encoding="utf-8-sig").write("\n".join(L) + "\n")
