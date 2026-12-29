# -*- coding: utf-8 -*-
"""Chay 5 phuong an (A, B, C, S, V) x 4 kich ban (+ muc vuot kha nang 1.700 xe/h), 5 lan moi to hop,
bo 5 phut dau; ghi thoi gian di, so lan dung, thoi gian cho, cho vao duong, CO2 va nhien lieu."""
import json, os, sys, xml.etree.ElementTree as ET
try:
    import libsumo as traci          # nhanh hon (cung cach goi nhu traci)
except ImportError:
    if "SUMO_HOME" in os.environ:
        sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
    import traci
import toi_uu_offset_C as T
import tao_dong_xe as DX
import tao_den_V as TV

os.chdir(os.path.dirname(os.path.abspath(__file__)))
BO_DAU = 300
NHOM = {"di_AD": "Lên Bạch Đằng", "ve_DA": "Về Phan Văn Hân", "ngang": "Đường ngang"}
offC = json.load(open("offset_C_4_kich_ban.json"))
offC["qua_tai_1700"] = offC["kb4_gan_qua_tai"]
offV = json.load(open("offset_V_4_kich_ban.json"))
offV["qua_tai_1700"] = offV["kb4_gan_qua_tai"]
DX.tao("qua_tai_1700", 1700, 1700)            # -> xe_qua_tai_1700.rou.xml
KB = list(DX.KICH_BAN) + ["qua_tai_1700"]
XANG = 0.745   # g/ml (khoi luong rieng xang)


def mot_lan(kb, pa, seed):
    if pa in "ABC":
        off = {"A": {k: 0 for k in "ABCD"}, "B": {"A": 0, "B": 36, "C": 99, "D": 112}, "C": offC[kb]}[pa]
        T.ghi_den(off, "_den.add.xml"); add = "_den.add.xml"
    elif pa == "V":                       # ban kich hoat co phoi hop: chu ky 50 s, offset V, vong tu duong ngang
        TV.ghi_den_V(offV[kb], "_den.add.xml", "NUL"); add = "_den.add.xml"
    else:
        add = "den_S_kich_hoat_SUMO.add.xml"
    traci.start(["sumo", "-n", "xvnt.net.xml", "-r", f"xe_{kb}.rou.xml", "-a", add, "--seed", str(seed),
                 "--end", "3900", "--tripinfo-output", "_kq.xml", "--device.emissions.probability", "1",
                 "--no-step-log", "true", "--no-warnings", "true"])
    if pa in "ABC":
        for n in "ABCD":
            traci.trafficlight.setProgram(n, "X")
    while traci.simulation.getTime() < 3900:
        traci.simulationStep()
    traci.close()
    r = [t for t in ET.parse("_kq.xml").getroot() if float(t.get("depart")) >= BO_DAU]
    out = {}
    for g in NHOM:
        ts = [t for t in r if t.get("id").startswith(g)]
        n = len(ts)
        em = [t.find("emissions") for t in ts]
        out[g] = [sum(float(t.get("duration")) for t in ts) / n,
                  sum(int(t.get("waitingCount")) for t in ts) / n,
                  sum(float(t.get("waitingTime")) for t in ts) / n,
                  sum(float(t.get("departDelay")) for t in ts) / n,
                  n,
                  sum(float(e.get("CO2_abs")) for e in em) / n / 1000,          # g/xe
                  sum(float(e.get("fuel_abs")) for e in em) / n / 1000 / XANG]  # ml/xe
    return out


TEN_NHOM = {"di_AD": "Len Bach Dang (A->D)", "ve_DA": "Ve Phan Van Han (D->A)", "ngang": "Duong ngang"}


def ghi_csv(kq, file="ket_qua_5_phuong_an.csv"):
    """Ghi bang ket qua (doc duoc bang Excel) tu ket_qua_5_phuong_an.json."""
    dong = ["Kich ban,Phuong an,Nhom xe,Thoi gian di TB (s),So lan dung TB,Thoi gian cho TB (s),Cho vao duong TB (s),"
            "So xe (TB/lan),CO2 TB (g/xe),Nhien lieu TB (ml/xe)"]
    for kb in KB:
        for pa in "ABCSV":
            if f"{kb}|{pa}" not in kq:
                continue
            for g, v in kq[f"{kb}|{pa}"].items():
                dong.append(f"{kb},{pa},{TEN_NHOM[g]},{v[0]:.0f},{v[1]:.2f},{v[2]:.1f},{v[3]:.1f},{v[4]:.0f},{v[5]:.0f},{v[6]:.0f}")
    open(file, "w", encoding="utf-8-sig", newline="").write("\r\n".join(dong) + "\r\n")


if __name__ == "__main__":
    PA = sys.argv[1] if len(sys.argv) > 1 else "ABCSV"
    kq = json.load(open("ket_qua_5_phuong_an.json")) if os.path.exists("ket_qua_5_phuong_an.json") else {}
    for kb in KB:
        seeds = range(11, 16) if kb != "qua_tai_1700" else range(11, 14)
        for pa in PA:
            acc = None
            for sd in seeds:
                o = mot_lan(kb, pa, sd)
                if acc is None:
                    acc = {g: [0.0] * 7 for g in o}
                for g in o:
                    for k in range(7):
                        acc[g][k] += o[g][k] / len(seeds)
            kq[f"{kb}|{pa}"] = acc
            print(kb, pa, {g: [round(v, 1) for v in a] for g, a in acc.items()}, flush=True)
            json.dump(kq, open("ket_qua_5_phuong_an.json", "w"), ensure_ascii=False, indent=1)
    ghi_csv(kq)
    for f in ("_den.add.xml", "_kq.xml"):
        if os.path.exists(f): os.remove(f)
