# -*- coding: utf-8 -*-
"""Chay mo phong trong SUMO GUI kem o dem nguoc tai 4 huong cua moi nut den.
Cach dung:  python chay_mo_phong.py A        (phuong an A - khong phoi hop, kich ban 2)
            python chay_mo_phong.py S kb4    (phuong an S - den kich hoat SUMO, kich ban 4)
Phuong an: A, B, C, S, V.  Kich ban: kb1 .. kb4 (mac dinh kb2 - trung binh).
Phuong an S (den kich hoat cua SUMO) va V (ban kich hoat co phoi hop) tu doi thoi gian xanh,
nen o dem nguoc chi la so giay DU KIEN. Phuong an V dung offset V cua kich ban da chon (chu ky 50 s).
"""
import os, sys, math

if "SUMO_HOME" in os.environ:
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
import traci, sumolib

THU_MUC = os.path.dirname(os.path.abspath(__file__))
PHUONG_AN = {"A": "A_khong_phoi_hop", "B": "B_song_xanh_1_chieu", "C": "C_toi_uu_hai_chieu", "S": "S_kich_hoat_SUMO",
             "V": "V_ban_kich_hoat"}
KICH_BAN = {"kb1": "kb1_thap_diem", "kb2": "kb2_trung_binh", "kb3": "kb3_cao_diem_chieu", "kb4": "kb4_gan_qua_tai"}
NUT_DEN = ["A", "B", "C", "D"]
MAU = {"xanh": (40, 170, 60, 255), "vang": (230, 180, 0, 255), "do": (210, 50, 50, 255)}
O_RONG, O_CAO = 5.5, 4.0      # kich thuoc o dem nguoc: rong x cao (m)
NANG_CHU = 0.7                # do nang chu len de so nam giua o (m)
KHOANG_CACH = 2.0             # khoang cach tu mep duong den o (m)


def loai_mau(ky_tu):
    if ky_tu in "Gg":
        return "xanh"
    if ky_tu in "yY":
        return "vang"
    return "do"


def tao_cac_o(net):
    """Moi huong vao nut: 1 o dem nguoc ben phai nguoi lai + 1 duong ke toi vach den."""
    cac_o = []
    for nut in NUT_DEN:
        da_co = set()
        for ket_noi in net.getTLS(nut).getConnections():
            lan_vao, _, chi_so = ket_noi
            canh = lan_vao.getEdge()
            if canh.getID() in da_co:
                continue
            da_co.add(canh.getID())
            # lan ngoai cung ben phai = lan so 0
            lan = canh.getLane(0)
            (x1, y1), (x2, y2) = lan.getShape()[-2:]
            d = math.hypot(x2 - x1, y2 - y1)
            hx, hy = (x2 - x1) / d, (y2 - y1) / d       # huong xe chay
            px, py = hy, -hx                             # phia ben phai
            nua = lan.getWidth() / 2
            # diem mep phai cua vach dung
            mx, my = x2 + px * nua, y2 + py * nua
            # tam o: lui ve phia sau vach mot chut, ra ngoai le duong
            cx = mx + px * (KHOANG_CACH + O_CAO / 2 + 0.5) - hx * (O_RONG / 2 + 1)
            cy = my + py * (KHOANG_CACH + O_CAO / 2 + 0.5) - hy * (O_RONG / 2 + 1)
            # o luon nam ngang tren man hinh de so de doc
            goc = [(cx - O_RONG / 2, cy - O_CAO / 2), (cx + O_RONG / 2, cy - O_CAO / 2),
                   (cx + O_RONG / 2, cy + O_CAO / 2), (cx - O_RONG / 2, cy + O_CAO / 2)]
            ten = "dem_%s_%s" % (nut, canh.getID())
            traci.polygon.add(ten, goc, MAU["do"], fill=True, polygonType="", layer=20)
            # SUMO ve chu lech xuong duoi tam hinh, nen dat "gia do chu" cao hon mot chut
            gx, gy = cx, cy + NANG_CHU
            traci.polygon.add("chu_" + ten, [(gx - 0.05, gy - 0.05), (gx + 0.05, gy - 0.05), (gx + 0.05, gy + 0.05), (gx - 0.05, gy + 0.05)],
                              (0, 0, 0, 0), fill=True, polygonType="", layer=21)
            # duong ke tu goc o gan duong nhat toi mep vach dung
            dx, dy = min(goc, key=lambda g: math.hypot(g[0] - mx, g[1] - my))
            traci.polygon.add("ke_" + ten, [(dx, dy), (mx, my)], (30, 30, 30, 255),
                              fill=False, polygonType="", layer=19, lineWidth=0.3)
            # lay tat ca chi so lien ket cua huong nay, dung lien ket di thang de tinh mau
            cac_o.append((ten, nut, chi_so))
    return cac_o


def con_lai(nut, chi_so):
    """Tra ve (mau hien tai, so giay con lai den khi mau doi)."""
    bay_gio = traci.simulation.getTime()
    ct = [c for c in traci.trafficlight.getAllProgramLogics(nut)
          if c.programID == traci.trafficlight.getProgram(nut)][0]
    pha = traci.trafficlight.getPhase(nut)
    giay = traci.trafficlight.getNextSwitch(nut) - bay_gio
    if giay <= 0:  # pha sap doi ngay trong buoc nay -> tinh theo pha ke tiep
        pha = (pha + 1) % len(ct.phases)
        giay = ct.phases[pha].duration
    mau = loai_mau(ct.phases[pha].state[chi_so])
    i = pha
    for _ in range(len(ct.phases)):
        i = (i + 1) % len(ct.phases)
        if loai_mau(ct.phases[i].state[chi_so]) != mau:
            break
        giay += ct.phases[i].duration
    return mau, max(0, math.ceil(giay - 1e-6))


def main():
    ma = (sys.argv[1] if len(sys.argv) > 1 else "A").upper()
    ten_pa = PHUONG_AN[ma]
    os.chdir(THU_MUC)
    net = sumolib.net.readNet("xvnt.net.xml")
    kb = KICH_BAN.get(sys.argv[2].lower(), "kb2_trung_binh") if len(sys.argv) > 2 else "kb2_trung_binh"
    if ma == "V":                     # V: ghi lai den theo offset V cua kich ban da chon
        import json, tao_den_V
        tao_den_V.ghi_den_V(json.load(open("offset_V_4_kich_ban.json"))[kb])
    them = "den_%s.add.xml,duong_ke.add.xml" % ten_pa
    lenh = ["sumo-gui", "-c", "chay_%s.sumocfg" % ten_pa,
            "-r", "xe_hinh_%s.rou.xml" % kb, "-a", them, "--gui-settings-file", "hienthi.xml", "--start", "false"]
    lenh += sys.argv[3:]
    traci.start(lenh)
    for nut in NUT_DEN:
        traci.trafficlight.setProgram(nut, ten_pa)
    cac_o = tao_cac_o(net)
    try:
        while traci.simulation.getMinExpectedNumber() > 0:
            for ten, nut, chi_so in cac_o:
                mau, giay = con_lai(nut, chi_so)
                traci.polygon.setColor(ten, MAU[mau])
                traci.polygon.setType("chu_" + ten, str(giay))
            traci.simulationStep()
        traci.close()
    except traci.exceptions.FatalTraCIError:
        pass  # nguoi dung dong cua so SUMO GUI


if __name__ == "__main__":
    main()
