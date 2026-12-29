# -*- coding: utf-8 -*-
"""Phuong an V - den ban kich hoat co phoi hop (semi-actuated coordinated).

Cach hoat dong (moi nut, chu ky chung 50 s, offset tim bang mo phong: toi_uu_offset_V.py -> offset_V_4_kich_ban.json):
  - Truc chinh Xo Viet Nghe Tinh la pha phoi hop: KHONG co vong tu, luon xanh tu dau chu ky
    (giay 0 = offset) den giay 25 - "diem nhuong" - de giu dai xanh xuyen suot.
    Trong SUMO: earliestEnd = 25, latestEnd = 33 (= diem nhuong + 8). Pha xanh truc chinh thuong bat dau
    SOM (cuoi chu ky truoc, khi duong ngang het xe) nen SUMO tinh 2 moc nay cho chu ky sau.
    Da thu (chu ky 90): chi dat earliestEnd, hoac latestEnd sat cuoi chu ky, thi pha xanh truc chinh
    bi cat con 10 s; latestEnd = diem nhuong + 8 thi truc chinh xanh dung 100% chu ky.
  - Duong ngang co VONG TU (E1) dat truoc vach dung. Pha xanh duong ngang:
      * toi thieu XANH_NGANG_MIN s, keo dai khi vong tu con thay xe toi (khoang cach giua 2 xe < MAX_GAP s),
      * phai ket thuc truoc giay 47 cua chu ky (latestEnd = chu ky - 3) de truc chinh xanh lai dung offset.
  - Duong ngang het xe som -> den chuyen ve truc chinh som ("tra xanh thua cho truc chinh").
  - Chu ky 50 s chon bang mo phong (thu 50/60/70/80/90 s o KB2 va KB4, 50 s tot nhat); khong xet
    chu ky ngan hon 50 s de con du thoi gian cho nguoi di bo qua duong.
Dung:  python tao_den_V.py [kb2_trung_binh]  -> den_V_ban_kich_hoat.add.xml (offset V cua kich ban)
       (danh_gia_tat_ca.py goi ghi_den_V(offset, file, "NUL") cho tung kich ban)
Kiem tra: kiem_tra_V.py (truc chinh co xanh du giay 0-42 moi chu ky khong)
"""
import json

CHU_KY = 50
XANH_CHINH = 25          # diem nhuong: truc chinh xanh it nhat tu giay 0 den giay 25 cua chu ky
VANG = 3
XANH_NGANG_MIN = 10      # xanh toi thieu duong ngang (s)
MAX_GAP = 3.0            # vong tu khong thay xe qua 3 s -> ket thuc xanh duong ngang
VONG_TU_CACH_VACH = 25   # m, vi tri vong tu duong ngang truoc vach dung

# trang thai den (giong den_A_khong_phoi_hop.add.xml) va lan cua tung nut
NUT = {
    "A": {"xanh": "GGGgrrrGGGgrrr", "vang": "yyyyrrryyyyrrr", "ngang": "rrrrGGgrrrrGGg", "vang_ngang": "rrrryyyrrrryyy",
          "lan_chinh": ["BA_0", "BA_1", "WA_0", "WA_1"], "lan_ngang": ["A1_in_0", "A2_in_0"]},
    "B": {"xanh": "GGgrrGGG", "vang": "yyyrryyy", "ngang": "rrrGGrrr", "vang_ngang": "rrryyrrr",
          "lan_chinh": ["AB_0", "AB_1", "CB_0", "CB_1"], "lan_ngang": ["B1_in_0"]},
    "C": {"xanh": "GGGgrrrrGGGgrrrr", "vang": "yyyyrrrryyyyrrrr", "ngang": "rrrrGGGgrrrrGGGg", "vang_ngang": "rrrryyyyrrrryyyy",
          "lan_chinh": ["BC_0", "BC_1", "DC_0", "DC_1"], "lan_ngang": ["C1_in_0", "C1_in_1", "C2_in_0", "C2_in_1"]},
    "D": {"xanh": "GGgrrrGGG", "vang": "yyyrrryyy", "ngang": "rrrGGGrrr", "vang_ngang": "rrryyyrrr",
          "lan_chinh": ["CD_0", "CD_1", "ED_0", "ED_1"], "lan_ngang": ["D1_in_0", "D1_in_1"]},
}


def ghi_den_V(off, file="den_V_ban_kich_hoat.add.xml", file_vong_tu="ketqua_vong_tu_V.xml", chu_ky=None, xanh_chinh=None):
    """off: {"A":0,"B":..,"C":..,"D":..} (s). file_vong_tu: noi ghi so lieu vong tu ("NUL" = khong ghi)."""
    import sumolib
    CHU_KY = chu_ky or globals()["CHU_KY"]
    XANH_CHINH = xanh_chinh or globals()["XANH_CHINH"]
    MOC_MUON = XANH_CHINH + 8                     # latestEnd truc chinh: 25 -> 33 (xem giai thich o dau file)
    net = sumolib.net.readNet("xvnt.net.xml")
    d = ['<?xml version="1.0" encoding="UTF-8"?>',
         "<!-- Phuong an V: den ban kich hoat co phoi hop. Truc chinh giu chu ky 90 s va offset;",
         f"     duong ngang co vong tu, xanh {XANH_NGANG_MIN}-{CHU_KY - XANH_CHINH - 2 * VANG} s theo xe toi. Tao bang tao_den_V.py -->",
         "<additional>"]
    for n, t in NUT.items():
        for ln in t["lan_ngang"]:
            pos = max(1.0, net.getLane(ln).getLength() - VONG_TU_CACH_VACH)
            d.append(f'    <inductionLoop id="vt_{ln}" lane="{ln}" pos="{pos:.1f}" period="300" file="{file_vong_tu}"/>')
    for n, t in NUT.items():
        d.append(f'    <tlLogic id="{n}" type="actuated" programID="V_ban_kich_hoat" offset="{off[n] % CHU_KY}">')
        d.append('        <param key="coordinated" value="true"/>')
        d.append(f'        <param key="cycleTime" value="{CHU_KY}"/>')
        d.append(f'        <param key="max-gap" value="{MAX_GAP}"/>')
        d.append('        <param key="jam-threshold" value="30"/>')
        d.append('        <param key="show-detectors" value="true"/>')
        for ln in t["lan_chinh"]:
            d.append(f'        <param key="{ln}" value="NO_DETECTOR"/>')       # truc chinh khong kich hoat
        for ln in t["lan_ngang"]:
            d.append(f'        <param key="{ln}" value="vt_{ln}"/>')           # vong tu duong ngang
        d.append(f'        <phase duration="{XANH_CHINH}" minDur="{XANH_NGANG_MIN}" maxDur="{CHU_KY}" earliestEnd="{XANH_CHINH}" latestEnd="{MOC_MUON}" '
                 f'state="{t["xanh"]}" name="truc chinh xanh"/>')
        d.append(f'        <phase duration="{VANG}" state="{t["vang"]}"/>')
        d.append(f'        <phase duration="{XANH_NGANG_MIN}" minDur="{XANH_NGANG_MIN}" maxDur="{CHU_KY - XANH_CHINH - 2 * VANG}" '
                 f'latestEnd="{CHU_KY - VANG}" state="{t["ngang"]}" name="duong ngang xanh (vong tu)"/>')
        d.append(f'        <phase duration="{VANG}" state="{t["vang_ngang"]}"/>')
        d.append("    </tlLogic>")
    d.append("</additional>")
    open(file, "w", encoding="utf-8").write("\n".join(d) + "\n")


if __name__ == "__main__":
    import sys
    off = json.load(open("offset_V_4_kich_ban.json"))[sys.argv[1] if len(sys.argv) > 1 else "kb2_trung_binh"]
    ghi_den_V(off)
    print("da ghi den_V_ban_kich_hoat.add.xml voi offset", off)
