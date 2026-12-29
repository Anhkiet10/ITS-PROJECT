# -*- coding: utf-8 -*-
"""Doi chung cho phuong an V: den CO DINH voi chu ky bat ky, offset tim bang mo phong (giong C).
Dung de tach tac dong cua chu ky ngan va tac dong cua vong tu.
Dung: python so_sanh_co_dinh_chu_ky.py kb2_trung_binh 50   (xanh moi pha = (chu ky - 6) / 2)"""
import sys, json, subprocess, os, re, xml.etree.ElementTree as ET
kb = sys.argv[1]; ck = int(sys.argv[2]); g = (ck - 6) // 2
MAU = open("den_A_khong_phoi_hop.add.xml", encoding="utf-8").read().replace('duration="42"', f'duration="{g}"').replace("A_khong_phoi_hop", "X")
tmp, kqf = f"_cd{ck}{kb[:3]}.add.xml", f"_cd{ck}{kb[:3]}.xml"
cache = {}
def tong(off, seeds=(1,)):
    k = (off["B"], off["C"], off["D"], seeds)
    if k in cache: return cache[k]
    s = MAU
    for n, v in off.items():
        s = re.sub(rf'(<tlLogic id="{n}" type="static" programID="X" offset=")[^"]*', rf"\g<1>{v}", s)
    open(tmp, "w").write(s); t = 0
    for sd in seeds:
        subprocess.run(["sumo","-n","xvnt.net.xml","-r",f"xe_{kb}.rou.xml","-a",tmp,"--seed",str(sd),"--end","3900",
                        "--tripinfo-output",kqf,"--no-step-log","--no-warnings"], check=True, capture_output=True)
        r = [x for x in ET.parse(kqf).getroot() if float(x.get("depart")) >= 300]
        t += sum(float(x.get("waitingTime"))+float(x.get("departDelay")) for x in r) / len(r) / len(seeds)
    cache[k] = t; return t
def leo(off):
    best = tong(off)
    for b in (10, 5, 2, 1):
        doi = True
        while doi:
            doi = False
            for n in "BCD":
                for d in (b, -b):
                    o = dict(off); o[n] = (o[n] + d) % ck; v = tong(o)
                    if v < best - 1e-9: best, off, doi = v, o, True
    return off, best
L = {"B": 404, "C": 1097, "D": 1247}
xp = [{"A": 0, **{n: round(L[n]/11.11) % ck for n in "BCD"}}, {"A": 0, **{n: 0 for n in "BCD"}},
      {"A": 0, **{n: round(-L[n]/11.11) % ck for n in "BCD"}}, {"A": 0, "B": ck // 2, "C": 0, "D": ck // 2}]
kq = sorted((leo(o) for o in xp), key=lambda x: x[1])
o, v = min(((o, tong(o, (11, 12, 13))) for o, _ in kq[:2]), key=lambda x: x[1])
print(json.dumps({"kb": kb, "co_dinh_chu_ky": ck, "xanh": g, "offset": o, "cho_TB_moi_xe": round(v, 2)}))
for f in (tmp, kqf): os.remove(f)
