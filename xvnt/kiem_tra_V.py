# -*- coding: utf-8 -*-
"""Kiem tra phuong an V: moi chu ky, truc chinh co xanh suot doan 0 -> diem nhuong (tinh tu offset) o ca 4 nut khong.
Dung: python kiem_tra_V.py [kb2_trung_binh]"""
import json, os, sys, collections
if "SUMO_HOME" in os.environ:
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
import traci
import tao_den_V as V
os.chdir(os.path.dirname(os.path.abspath(__file__)))
kb = sys.argv[1] if len(sys.argv) > 1 else "kb2_trung_binh"
off = json.load(open("offset_V_4_kich_ban.json"))[kb]
CK, G = V.CHU_KY, V.XANH_CHINH
V.ghi_den_V(off, "_kt_V.add.xml", "NUL")
traci.start(["sumo", "-n", "xvnt.net.xml", "-r", f"xe_{kb}.rou.xml", "-a", "_kt_V.add.xml", "--end", "3900",
             "--no-step-log", "true", "--no-warnings", "true"])
loi = collections.Counter(); dem = collections.Counter(); ngang = collections.defaultdict(list)
truoc = {n: None for n in "ABCD"}; bd = {n: 0.0 for n in "ABCD"}
while traci.simulation.getTime() < 3900:
    traci.simulationStep()
    t = traci.simulation.getTime()
    for n in "ABCD":
        p = traci.trafficlight.getPhase(n)
        tic = (t - off[n]) % CK
        if t > 300 and 1 <= tic <= G - 1:       # giay 1..24 cua chu ky: truc chinh phai xanh
            dem[n] += 1
            if p != 0:
                loi[n] += 1
        if p != truoc[n]:
            if truoc[n] == 2 and t > 300:
                ngang[n].append(t - bd[n])
            truoc[n], bd[n] = p, t
traci.close()
os.remove("_kt_V.add.xml")
for n in "ABCD":
    g = ngang[n]
    print(f"Nut {n}: offset {off[n]:>2} s | truc chinh xanh dung giay 1-{G - 1}: {100 * (1 - loi[n] / dem[n]):.1f}% "
          f"| xanh duong ngang {min(g):.0f}-{max(g):.0f} s (TB {sum(g) / len(g):.1f})")
