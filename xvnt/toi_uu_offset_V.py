# -*- coding: utf-8 -*-
"""Tim offset cho phuong an V (ban kich hoat co phoi hop) bang mo phong, giong toi_uu_offset_C.py
nhung luc chay da co vong tu duong ngang (den V that). Chu ky chung mac dinh 50 s, truc chinh 25 s.
Dung:  python toi_uu_offset_V.py kb2_trung_binh [chu_ky] [xanh_truc_chinh]
       python toi_uu_offset_V.py tat_ca      -> chay 4 kich ban, ghi offset_V_4_kich_ban.json
Cach tim: giu offset A = 0; thu doi lan luot offset B, C, D voi buoc 10, 5, 2, 1 s, giu thay doi nao
lam giam thoi gian cho trung binh moi xe (ke ca cho vao duong); lap tu 4 diem xuat phat; 2 bo tot nhat
chay lai 3 lan (hat giong 11-13) de chon bo cuoi."""
import sys, json, subprocess, os, xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
import tao_den_V as V
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def tim(kb, ck=50, xc=25):
    cache = {}
    def tong(off, seeds=(1,)):
        k = (off["B"], off["C"], off["D"], seeds)
        if k in cache: return cache[k]
        s = 0
        for sd in seeds:
            V.ghi_den_V(off, f"_tc{ck}{kb[:3]}.add.xml", "NUL", ck, xc)
            subprocess.run(["sumo","-n","xvnt.net.xml","-r",f"xe_{kb}.rou.xml","-a",f"_tc{ck}{kb[:3]}.add.xml","--seed",str(sd),"--end","3900",
                            "--tripinfo-output",f"_tc{ck}{kb[:3]}.xml","--no-step-log","--no-warnings"], check=True, capture_output=True)
            r = [t for t in ET.parse(f"_tc{ck}{kb[:3]}.xml").getroot() if float(t.get("depart")) >= 300]
            s += sum(float(t.get("waitingTime"))+float(t.get("departDelay")) for t in r) / len(r) / len(seeds)
        cache[k] = s; return s
    def leo(off):
        best = tong(off)
        for b in (10, 5, 2, 1):
            doi = True
            while doi:
                doi = False
                for n in "BCD":
                    for d in (b, -b):
                        o = dict(off); o[n] = (o[n] + d) % ck
                        v = tong(o)
                        if v < best - 1e-9: best, off, doi = v, o, True
        return off, best
    L = {"B": 404, "C": 1097, "D": 1247}
    xp = [{"A": 0, **{n: round(L[n]/11.11) % ck for n in "BCD"}},           # song xanh chieu len
          {"A": 0, **{n: 0 for n in "BCD"}},
          {"A": 0, **{n: round(-L[n]/11.11) % ck for n in "BCD"}},          # song xanh chieu ve
          {"A": 0, "B": ck // 2, "C": 0, "D": ck // 2}]
    kq = sorted((leo(o) for o in xp), key=lambda x: x[1])
    o2 = [(o, tong(o, (11, 12, 13))) for o, _ in kq[:2]]
    o, v = min(o2, key=lambda x: x[1])
    print(json.dumps({"kb": kb, "chu_ky": ck, "xanh_chinh": xc, "offset": o, "cho_TB_moi_xe": round(v, 2), "so_lan_chay": len(cache)}), flush=True)
    for f in (f"_tc{ck}{kb[:3]}.add.xml", f"_tc{ck}{kb[:3]}.xml"):
        os.remove(f)
    return o


if __name__ == "__main__":
    if sys.argv[1] == "tat_ca":
        KB = ["kb1_thap_diem", "kb2_trung_binh", "kb3_cao_diem_chieu", "kb4_gan_qua_tai"]
        with ProcessPoolExecutor(4) as ex:
            kq = dict(zip(KB, ex.map(tim, KB)))
        json.dump(kq, open("offset_V_4_kich_ban.json", "w"), indent=1)
        print("da ghi offset_V_4_kich_ban.json")
    else:
        tim(sys.argv[1], *map(int, sys.argv[2:4]))
