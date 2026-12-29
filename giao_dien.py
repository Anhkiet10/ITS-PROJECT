# -*- coding: utf-8 -*-
"""
GIAO DIỆN SO SÁNH CÁC PHƯƠNG ÁN ĐIỀU KHIỂN ĐÈN – TUYẾN XÔ VIẾT NGHỆ TĨNH
Chạy:  streamlit run giao_dien.py        (hoặc bấm đúp mo_giao_dien.bat)

Giao diện đọc mọi dữ liệu và script trong thư mục "xvnt" nằm CẠNH file này
(đường dẫn tương đối, nên clone repo về máy nào cũng chạy được).
"""
import io
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------------
# ĐƯỜNG DẪN
# ----------------------------------------------------------------------------
THU_MUC_CODE = Path(__file__).resolve().parent
XVNT = THU_MUC_CODE / "xvnt"          # thư mục chứa mô hình SUMO và kết quả

# ----------------------------------------------------------------------------
# THÔNG TIN CỐ ĐỊNH CỦA ĐỀ TÀI
# ----------------------------------------------------------------------------
NUT = ["A", "B", "C", "D"]
TEN_NUT = {"A": "Phan Văn Hân", "B": "Nguyễn Văn Lạc", "C": "Hàng Xanh (Điện Biên Phủ)", "D": "Bạch Đằng"}
VI_TRI = {"A": 0, "B": 404, "C": 1097, "D": 1247}          # m, tính từ nút A
V_TK = 40 / 3.6                                            # tốc độ thiết kế, m/s

PHUONG_AN = {
    "A": {"ten": "A. Không phối hợp", "mau": "#257de0", "loai": "Cố định"},
    "B": {"ten": "B. Sóng xanh một chiều", "mau": "#f47230", "loai": "Cố định"},
    "C": {"ten": "C. Tối ưu hai chiều", "mau": "#00b894", "loai": "Cố định"},
    "S": {"ten": "S. Kích hoạt (có sẵn của SUMO)", "mau": "#f2a600", "loai": "Kích hoạt, không phối hợp"},
    "V": {"ten": "V. Bán kích hoạt có phối hợp (vòng từ)", "mau": "#ee7fac", "loai": "Kích hoạt có phối hợp"},
}
KICH_BAN = {
    "kb1_thap_diem": {"ten": "KB1 – Thấp điểm", "ngan": "KB1", "luu_luong": (500, 500), "tai": "~33% / ~36%"},
    "kb2_trung_binh": {"ten": "KB2 – Trung bình", "ngan": "KB2", "luu_luong": (800, 800), "tai": "~53% / ~58%"},
    "kb3_cao_diem_chieu": {"ten": "KB3 – Cao điểm lệch chiều", "ngan": "KB3", "luu_luong": (1150, 650), "tai": "~76% / ~47%"},
    "kb4_gan_qua_tai": {"ten": "KB4 – Gần quá tải", "ngan": "KB4", "luu_luong": (1400, 1250), "tai": "~93% / ~91%"},
    "qua_tai_1700": {"ten": "Vượt khả năng (1.700 xe/h)", "ngan": "1.700", "luu_luong": (1700, 1700),
                     "tai": "vượt khả năng của đèn cố định"},
}
NHOM_XE = {"di_AD": "Lên Bạch Đằng (A→D)", "ve_DA": "Về Phan Văn Hân (D→A)", "ngang": "Đường ngang"}
CHI_SO = {   # tên hiển thị: (chỉ số trong file kết quả, đơn vị, số lẻ)
    "Thời gian chờ": ("cho", "s/xe", 1),
    "Số lần dừng": ("dung", "lần/xe", 2),
    "Thời gian đi": ("di", "s/xe", 0),
    "CO₂": ("co2", "g/xe", 0),
    "Nhiên liệu": ("nl", "ml/xe", 0),
}
OFFSET_B = {"A": 0, "B": 36, "C": 99, "D": 112}

st.set_page_config(page_title="Làn sóng xanh – Xô Viết Nghệ Tĩnh", page_icon="🚦", layout="wide")


# ----------------------------------------------------------------------------
# ĐỌC DỮ LIỆU
# ----------------------------------------------------------------------------
@st.cache_data
def doc_json(ten_file, mtime):     # mtime (thời điểm sửa file) để tự đọc lại khi file đổi; KHÔNG đặt tên có "_" đầu
                                   # vì Streamlit bỏ qua tham số bắt đầu bằng "_" khi so bộ nhớ đệm
    with open(XVNT / ten_file, encoding="utf-8") as f:
        return json.load(f)


def doc(ten_file):
    p = XVNT / ten_file
    return doc_json(ten_file, p.stat().st_mtime) if p.exists() else None


def lam_tron(x, so_le=0):
    """Làm tròn, trả về None nếu chưa có số liệu (ví dụ phương án chưa chạy đánh giá)."""
    return None if x is None else round(x, so_le) if so_le else round(x)


def gia_tri(kq, kb, pa, nhom, chi_so):
    """Lấy 1 chỉ số của 1 nhóm xe ('tat_ca' = trung bình có trọng số theo số xe)."""
    a = kq.get(f"{kb}|{pa}")
    if a is None:
        return None
    def mot(v):   # v = [đi, dừng, chờ, chờ vào đường, số xe, CO2, nhiên liệu]
        return {"di": v[0], "dung": v[1], "cho": v[2] + v[3], "co2": v[5], "nl": v[6]}[chi_so]
    if nhom != "tat_ca":
        return mot(a[nhom])
    n = sum(v[4] for v in a.values())
    return sum(v[4] * mot(v) for v in a.values()) / n


def offset_cua(pa, kb):
    if pa == "A":
        return {k: 0 for k in NUT}, 90
    if pa == "B":
        return dict(OFFSET_B), 90
    if pa == "C":
        o = doc("offset_C_4_kich_ban.json") or {}
        return o.get(kb, o.get("kb4_gan_qua_tai")), 90
    if pa == "V":
        o = doc("offset_V_4_kich_ban.json") or {}
        return o.get(kb, o.get("kb4_gan_qua_tai")), 50
    return None, None


def xanh_chinh(ck):
    """Xanh trục chính dùng để tính băng thông: 42 s (đèn cố định, chu kỳ 90 s); V: 25 s bảo đảm mỗi chu kỳ."""
    return 42 if ck == 90 else 25


# ----------------------------------------------------------------------------
# BĂNG THÔNG XANH VÀ BIỂU ĐỒ KHÔNG GIAN – THỜI GIAN
# ----------------------------------------------------------------------------
def bang_thong(off, chu_ky, xanh_hieu, v=V_TK, chieu="len"):
    """Băng thông (s) và thời điểm bắt đầu dải xanh tại nút đầu tuyến của 1 chiều."""
    goc = "A" if chieu == "len" else "D"
    t = np.arange(0, chu_ky, 0.1)
    ok = np.ones_like(t, dtype=bool)
    for n in NUT:
        tre = abs(VI_TRI[n] - VI_TRI[goc]) / v
        ok &= ((t + tre - off[n]) % chu_ky) < xanh_hieu
    if ok.all():
        return float(chu_ky), 0.0
    if not ok.any():
        return 0.0, 0.0
    k = int(np.argmin(ok)); r = np.roll(ok, -k)
    best = cur = bd = bat_dau = 0
    for i, x in enumerate(r):
        if x:
            if cur == 0:
                bd = i
            cur += 1
            if cur > best:
                best, bat_dau = cur, bd
        else:
            cur = 0
    return round(best * 0.1, 1), ((bat_dau + k) * 0.1) % chu_ky


def bieu_do_khong_gian(off, chu_ky, xanh, v=V_TK, tieu_de="", t_max=270):
    """xanh = thời gian xanh (chưa gồm 3 s vàng) của trục chính."""
    fig = go.Figure()
    for n in NUT:
        y = VI_TRI[n]
        for k in range(-3, int(t_max // chu_ky) + 3):
            b0 = off[n] + k * chu_ky
            for s, d, mau, ten in ((b0, xanh, "#2e9e44", "Xanh"), (b0 + xanh, 3, "#f2a600", "Vàng"),
                                   (b0 + xanh + 3, chu_ky - xanh - 3, "#d64541", "Đỏ")):
                s0, s1 = max(s, 0), min(s + d, t_max)
                if s1 > s0:
                    fig.add_trace(go.Scatter(x=[s0, s1], y=[y, y], mode="lines", line=dict(color=mau, width=9),
                                             hovertemplate=f"{TEN_NUT[n]}<br>{ten}: %{{x:.0f}} s<extra></extra>",
                                             showlegend=False))
    L = VI_TRI["D"]; tL = L / v
    for chieu, mau, ten in (("len", "rgba(37,125,224,0.25)", "Dải xanh chiều lên"),
                            ("xuong", "rgba(244,114,48,0.25)", "Dải xanh chiều xuống")):
        bw, t0 = bang_thong(off, chu_ky, xanh + 3, v, chieu)
        if bw <= 0:
            continue
        for k in range(-3, int(t_max // chu_ky) + 3):
            a = t0 + k * chu_ky
            xs = [a, a + bw, a + bw + tL, a + tL, a]
            ys = [0, 0, L, L, 0] if chieu == "len" else [L, L, 0, 0, L]
            fig.add_trace(go.Scatter(x=xs, y=ys, fill="toself", fillcolor=mau, line=dict(width=0),
                                     mode="lines", name=ten, showlegend=(k == 0), hoverinfo="skip"))
    fig.update_layout(title=tieu_de, height=430, margin=dict(l=10, r=10, t=50, b=10),
                      xaxis=dict(title="Thời gian (s)", range=[0, t_max], gridcolor="#eee"),
                      yaxis=dict(title="Vị trí (m)", tickvals=[VI_TRI[n] for n in NUT],
                                 ticktext=[f"{n} · {TEN_NUT[n]}" for n in NUT], range=[-60, L + 60]),
                      plot_bgcolor="white", legend=dict(orientation="h", y=1.08, x=0))
    return fig


# ----------------------------------------------------------------------------
# MỞ SUMO VÀ CHẠY SCRIPT
# ----------------------------------------------------------------------------
def mo_sumo(pa, kb_ngan):
    """Mở SUMO GUI (có xe hình hộp, ô đếm ngược) trong một cửa sổ dòng lệnh riêng."""
    lenh = [sys.executable, str(XVNT / "chay_mo_phong.py"), pa, kb_ngan]
    co = subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0
    subprocess.Popen(lenh, cwd=str(XVNT), creationflags=co)


def kiem_tra_sumo():
    home = os.environ.get("SUMO_HOME")
    return bool(home) and Path(home).exists(), home


# ----------------------------------------------------------------------------
# THANH BÊN
# ----------------------------------------------------------------------------
kq = doc("ket_qua_5_phuong_an.json")
st.sidebar.title("🚦 Làn sóng xanh")
st.sidebar.caption("Xô Viết Nghệ Tĩnh · Phan Văn Hân → Bạch Đằng")
trang = st.sidebar.radio("Mục", ["Tổng quan", "So sánh phương án", "Chi tiết phương án", "Xem mô phỏng SUMO",
                                 "Biểu đồ không gian – thời gian", "Tự chỉnh offset", "Chạy lại đánh giá",
                                 "Thuật ngữ"])
ok_sumo, sumo_home = kiem_tra_sumo()
st.sidebar.divider()
st.sidebar.markdown(f"**Thư mục mô hình:** `{XVNT}`")
st.sidebar.markdown(("✅ Tìm thấy SUMO" if ok_sumo else "⚠️ Chưa thấy biến SUMO_HOME – nút mở SUMO có thể không chạy"))
if kq is None:
    st.error(f"Không tìm thấy `ket_qua_5_phuong_an.json` trong `{XVNT}`. Hãy kiểm tra thư mục xvnt nằm cạnh giao_dien.py.")
    st.stop()


# ============================================================================
# 1. TỔNG QUAN
# ============================================================================
if trang == "Tổng quan":
    st.title("Phối hợp đèn tín hiệu theo làn sóng xanh")
    st.markdown("**Trường hợp nghiên cứu:** đường Xô Viết Nghệ Tĩnh (Bình Thạnh, TP.HCM), "
                "đoạn 4 nút đèn từ Phan Văn Hân đến Bạch Đằng. Mô phỏng bằng SUMO, hình dạng tuyến lấy từ OpenStreetMap.")
    c1, c2 = st.columns([1, 1.4])
    with c1:
        if (XVNT / "so_do_tuyen.png").exists():
            st.image(str(XVNT / "so_do_tuyen.png"), caption="Sơ đồ tuyến trong SUMO")
    with c2:
        st.subheader("4 nút giao")
        st.dataframe(pd.DataFrame([
            {"Nút": n, "Giao với": TEN_NUT[n], "Vị trí từ A (m)": VI_TRI[n],
             "Cách nút trước (m)": "—" if n == "A" else str(VI_TRI[n] - VI_TRI[NUT[NUT.index(n) - 1]])} for n in NUT]),
            hide_index=True, width="stretch")
        st.subheader("Thông số chung")
        st.markdown("- Trục chính 2 làn mỗi chiều, tốc độ thiết kế **40 km/h**\n"
                    "- Đèn cố định: chu kỳ **90 s**, mỗi pha 42 s xanh + 3 s vàng\n"
                    "- Phương án V: chu kỳ chung **50 s**; trục chính luôn xanh 25 s đầu chu kỳ, "
                    "đường ngang xanh 10–19 s theo vòng từ, thời gian thừa trả lại cho trục chính\n"
                    "- Mỗi kết quả là trung bình 5 lần chạy, bỏ 5 phút đầu")
    st.subheader("Kịch bản lưu lượng")
    st.dataframe(pd.DataFrame([{"Kịch bản": v["ten"], "Lên Bạch Đằng (xe/h)": v["luu_luong"][0],
                                "Về Phan Văn Hân (xe/h)": v["luu_luong"][1], "Mức tải": v["tai"]}
                               for v in KICH_BAN.values()]), hide_index=True, width="stretch")
    st.subheader("Năm phương án")
    st.dataframe(pd.DataFrame([{"Phương án": v["ten"], "Loại đèn": v["loai"]} for v in PHUONG_AN.values()]),
                 hide_index=True, width="stretch")
    st.info("Xem kết quả so sánh ở mục **So sánh phương án** bên trái.")


# ============================================================================
# 2. SO SÁNH PHƯƠNG ÁN
# ============================================================================
elif trang == "So sánh phương án":
    st.title("So sánh phương án")
    c1, c2, c3 = st.columns([1.2, 2, 1])
    kb = c1.selectbox("Kịch bản", list(KICH_BAN), index=1, format_func=lambda k: KICH_BAN[k]["ten"])
    chon = c2.multiselect("Chọn từ 2 phương án trở lên (phương án đầu tiên là mốc so sánh)",
                          list(PHUONG_AN), default=["A", "C", "S", "V"], format_func=lambda p: PHUONG_AN[p]["ten"])
    nhom = c3.selectbox("Nhóm xe", ["tat_ca"] + list(NHOM_XE),
                        format_func=lambda g: "Tất cả xe" if g == "tat_ca" else NHOM_XE[g])
    if len(chon) < 2:
        st.warning("Hãy chọn ít nhất 2 phương án để so sánh.")
        st.stop()

    goc = chon[0]
    st.caption(f"Mốc so sánh: **{PHUONG_AN[goc]['ten']}**. Số màu xanh là tốt hơn mốc.")
    for ten_cs, (cs, dv, le) in CHI_SO.items():
        if cs == "di" and nhom == "tat_ca":
            continue   # thời gian đi của đường ngang ngắn, gộp lại không có ý nghĩa
        cols = st.columns(len(chon) + 1)
        cols[0].markdown(f"**{ten_cs}**  \n<span style='color:#888'>{dv}</span>", unsafe_allow_html=True)
        v0 = gia_tri(kq, kb, goc, nhom, cs)
        for col, pa in zip(cols[1:], chon):
            v = gia_tri(kq, kb, pa, nhom, cs)
            if v is None:
                col.metric(PHUONG_AN[pa]["ten"], "—", "chưa có số liệu", delta_color="off")
                continue
            delta = None if pa == goc or not v0 else f"{(v - v0) / v0 * 100:+.0f}%"
            col.metric(PHUONG_AN[pa]["ten"], f"{v:.{le}f}".replace(".", ","), delta, delta_color="inverse")

    st.divider()
    t1, t2, t3 = st.tabs(["Theo nhóm xe", "Qua các kịch bản", "Bảng số liệu và xuất Excel"])
    with t1:
        ten_cs = st.radio("Chỉ số", list(CHI_SO), horizontal=True, key="cs1")
        cs, dv, le = CHI_SO[ten_cs]
        fig = go.Figure()
        for pa in chon:
            y = [gia_tri(kq, kb, pa, g, cs) for g in NHOM_XE]
            fig.add_bar(name=PHUONG_AN[pa]["ten"], x=list(NHOM_XE.values()), y=y, marker_color=PHUONG_AN[pa]["mau"],
                        text=["" if v is None else f"{v:.{le}f}" for v in y], textposition="outside")
        fig.update_layout(barmode="group", height=420, yaxis_title=f"{ten_cs} ({dv})", plot_bgcolor="white",
                          legend=dict(orientation="h", y=1.12), margin=dict(t=40))
        st.plotly_chart(fig, width="stretch")
    with t2:
        ten_cs = st.radio("Chỉ số", list(CHI_SO), horizontal=True, key="cs2")
        cs, dv, le = CHI_SO[ten_cs]
        gom_qt = st.checkbox("Gồm cả mức vượt khả năng 1.700 xe/h (số rất lớn với đèn cố định)", value=False)
        ds_kb = [k for k in KICH_BAN if gom_qt or k != "qua_tai_1700"]
        fig = go.Figure()
        for pa in chon:
            y = [gia_tri(kq, k, pa, nhom, cs) for k in ds_kb]
            fig.add_bar(name=PHUONG_AN[pa]["ten"], x=[KICH_BAN[k]["ngan"] for k in ds_kb], y=y,
                        marker_color=PHUONG_AN[pa]["mau"])
        fig.update_layout(barmode="group", height=420, yaxis_title=f"{ten_cs} ({dv})", plot_bgcolor="white",
                          legend=dict(orientation="h", y=1.12), margin=dict(t=40))
        st.plotly_chart(fig, width="stretch")
    with t3:
        dong = []
        for k in KICH_BAN:
            for pa in chon:
                if f"{k}|{pa}" not in kq:
                    continue
                for g in NHOM_XE:
                    v = kq[f"{k}|{pa}"][g]
                    dong.append({"Kịch bản": KICH_BAN[k]["ten"], "Phương án": PHUONG_AN[pa]["ten"],
                                 "Nhóm xe": NHOM_XE[g], "Thời gian đi (s)": round(v[0]), "Số lần dừng": round(v[1], 2),
                                 "Thời gian chờ (s)": round(v[2], 1), "Chờ vào đường (s)": round(v[3], 1),
                                 "Số xe (TB/lần)": round(v[4]), "CO₂ (g/xe)": round(v[5]),
                                 "Nhiên liệu (ml/xe)": round(v[6])})
        df = pd.DataFrame(dong)
        st.dataframe(df, hide_index=True, width="stretch", height=420)
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            df.to_excel(w, index=False, sheet_name="So sanh")
            tom = pd.DataFrame([{"Kịch bản": KICH_BAN[k]["ten"],
                                 **{f"{PHUONG_AN[p]['ten']} – chờ (s)": lam_tron(gia_tri(kq, k, p, "tat_ca", "cho"), 1) for p in chon},
                                 **{f"{PHUONG_AN[p]['ten']} – CO₂ (g)": lam_tron(gia_tri(kq, k, p, "tat_ca", "co2")) for p in chon}}
                                for k in KICH_BAN])
            tom.to_excel(w, index=False, sheet_name="Tom tat")
        st.download_button("⬇️ Tải bảng Excel", buf.getvalue(), file_name="so_sanh_phuong_an.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


# ============================================================================
# 3. CHI TIẾT PHƯƠNG ÁN
# ============================================================================
elif trang == "Chi tiết phương án":
    st.title("Chi tiết phương án")
    pa = st.radio("Phương án", list(PHUONG_AN), horizontal=True, format_func=lambda p: PHUONG_AN[p]["ten"])
    MO_TA = {
        "A": ("4 đèn bật xanh cùng lúc (offset = 0), chu kỳ 90 s, mỗi pha 42 s xanh + 3 s vàng.",
              "Đơn giản, làm mốc so sánh.", "Xe gần như luôn gặp đỏ ở nút kế tiếp."),
        "B": ("Offset = khoảng cách ÷ tốc độ (40 km/h ≈ 11,1 m/s): B = 404/11,1 ≈ 36 s; C = 1.097/11,1 ≈ 99 s; "
              "D = 1.247/11,1 ≈ 112 s. Tính hoàn toàn trên giấy, giống nhau ở mọi kịch bản.",
              "Chiều lên Bạch Đằng gần như không phải dừng khi đường vắng.",
              "Chiều về bị thiệt, có lúc dừng nhiều hơn cả khi không phối hợp."),
        "C": ("Offset tìm bằng mô phỏng (toi_uu_offset_C.py): thử lần lượt offset của B, C, D với bước 10 → 5 → 2 → 1 s, "
              "giữ bộ cho tổng thời gian chờ của mọi xe nhỏ nhất. Offset B luôn ≈ nửa chu kỳ – hệ phối hợp luân phiên.",
              "Tốt cho cả hai chiều; tốt nhất trong các phương án đèn cố định.",
              "Vẫn là đèn cố định; khi lưu lượng vượt khả năng thì không cứu được."),
        "S": ("Chế độ “actuated” có sẵn của SUMO: mỗi nút tự kéo dài xanh 15–60 s khi đầu dò còn thấy xe tới. "
              "Các nút độc lập, không có làn sóng xanh. Dùng làm đối chứng cho phối hợp đèn.",
              "Rất tốt khi đường vắng và vừa vì chu kỳ tự rút ngắn.",
              "Không phối hợp giữa các nút nên không có làn sóng xanh."),
        "V": ("Kiểu đèn phổ biến trên các trục chính ở Mỹ (semi-actuated coordinated). Cả tuyến dùng chung chu kỳ 50 s "
              "và offset tìm bằng mô phỏng (toi_uu_offset_V.py). Trục chính không có vòng từ, luôn xanh từ giây 0 đến "
              "giây 25 của chu kỳ để giữ làn sóng xanh. Đường ngang có vòng từ cách vạch dừng 25 m: xanh tối thiểu 10 s, "
              "kéo dài khi xe còn tới cách nhau dưới 3 s, tối đa 19 s. Đường ngang hết xe sớm thì đèn trả xanh cho trục chính.",
              "Tốt nhất khi đường đông và khi vượt khả năng; xe trục chính dừng ít nhất; CO₂ thấp nhất ở mọi kịch bản.",
              "Đường ngang chờ lâu hơn S; chu kỳ và offset vẫn chọn sẵn theo kịch bản; "
              "vòng từ khó đếm xe máy và phải cắt mặt đường để lắp."),
    }
    cach, uu, nhuoc = MO_TA[pa]
    st.markdown(f"**Cách hoạt động:** {cach}")
    c1, c2 = st.columns(2)
    c1.success(f"**Ưu điểm:** {uu}")
    c2.warning(f"**Hạn chế:** {nhuoc}")
    if pa != "S":
        st.subheader("Offset theo kịch bản")
        dong = []
        for k in KICH_BAN:
            o, ck = offset_cua(pa, k)
            bl, _ = bang_thong(o, ck, xanh_chinh(ck) + 3, chieu="len")
            bx, _ = bang_thong(o, ck, xanh_chinh(ck) + 3, chieu="xuong")
            dong.append({"Kịch bản": KICH_BAN[k]["ten"], "Chu kỳ (s)": ck,
                         **{f"Offset {n} (s)": o[n] for n in NUT},
                         "Băng thông lên (s)": bl, "Băng thông xuống (s)": bx})
        st.dataframe(pd.DataFrame(dong), hide_index=True, width="stretch")
        if pa == "V":
            st.caption("Băng thông của V tính với 25 s xanh bảo đảm mỗi chu kỳ; khi đường ngang vắng, trục chính còn "
                       "xanh lâu hơn nên dải xanh thực tế rộng hơn. Mức 1.700 xe/h dùng chung offset của KB4.")
    st.subheader("Kết quả theo kịch bản (tất cả xe)")
    st.dataframe(pd.DataFrame([{"Kịch bản": KICH_BAN[k]["ten"],
                                "Thời gian chờ (s/xe)": lam_tron(gia_tri(kq, k, pa, "tat_ca", "cho"), 1),
                                "Số lần dừng (lần/xe)": lam_tron(gia_tri(kq, k, pa, "tat_ca", "dung"), 2),
                                "CO₂ (g/xe)": lam_tron(gia_tri(kq, k, pa, "tat_ca", "co2")),
                                "Nhiên liệu (ml/xe)": lam_tron(gia_tri(kq, k, pa, "tat_ca", "nl"))} for k in KICH_BAN]),
                 hide_index=True, width="stretch")


# ============================================================================
# 4. XEM MÔ PHỎNG SUMO
# ============================================================================
elif trang == "Xem mô phỏng SUMO":
    st.title("Xem mô phỏng trong SUMO")
    st.markdown("Chọn phương án và kịch bản, bấm **Mở SUMO**. SUMO GUI mở ra kèm xe hình hộp, ô đếm ngược và vạch kẻ; "
                "bấm nút **Play** (tam giác xanh) để xe chạy. Một cửa sổ dòng lệnh đi kèm – **đừng đóng** khi đang xem.")
    c1, c2 = st.columns(2)
    pa = c1.radio("Phương án", list(PHUONG_AN), format_func=lambda p: PHUONG_AN[p]["ten"])
    kb = c2.radio("Kịch bản", [k for k in KICH_BAN if k != "qua_tai_1700"], index=1,
                  format_func=lambda k: KICH_BAN[k]["ten"])
    if pa in "SV":
        st.info("Với phương án kích hoạt, ô đếm ngược chỉ là số giây **dự kiến** vì thời gian xanh thay đổi khi chạy.")
    if st.button("▶️ Mở SUMO", type="primary"):
        try:
            mo_sumo(pa, KICH_BAN[kb]["ngan"].lower())
            st.success(f"Đang mở SUMO: {PHUONG_AN[pa]['ten']} – {KICH_BAN[kb]['ten']}. Cửa sổ có thể mất vài giây để hiện.")
        except Exception as e:
            st.error(f"Không mở được SUMO: {e}")
    with st.expander("Mở không được?"):
        st.markdown("- Kiểm tra đã cài SUMO và mở được **SUMO GUI** từ menu Start.\n"
                    "- Mở Command Prompt, gõ `echo %SUMO_HOME%` – phải ra thư mục cài SUMO.\n"
                    f"- Thử chạy tay: vào `{XVNT}` và bấm đúp `chay_{pa}.bat` (nếu có).")


# ============================================================================
# 5. BIỂU ĐỒ KHÔNG GIAN – THỜI GIAN
# ============================================================================
elif trang == "Biểu đồ không gian – thời gian":
    st.title("Biểu đồ không gian – thời gian")
    st.markdown("Vạch ngang: đèn của trục chính tại 4 nút (xanh / vàng / đỏ). Dải màu: **dải xanh** – xe chạy đúng 40 km/h "
                "trong dải này đi qua cả 4 nút không gặp đỏ. Rê chuột để xem số.")
    c1, c2 = st.columns(2)
    pa = c1.radio("Phương án", ["A", "B", "C", "V"], index=2, horizontal=True, format_func=lambda p: PHUONG_AN[p]["ten"])
    kb = c2.selectbox("Kịch bản (ảnh hưởng offset của C và V)", [k for k in KICH_BAN if k != "qua_tai_1700"], index=1,
                      format_func=lambda k: KICH_BAN[k]["ten"])
    o, ck = offset_cua(pa, kb)
    xanh = xanh_chinh(ck)
    bl, _ = bang_thong(o, ck, xanh + 3, chieu="len"); bx, _ = bang_thong(o, ck, xanh + 3, chieu="xuong")
    m1, m2, m3 = st.columns(3)
    m1.metric("Băng thông chiều lên", f"{bl:.0f} s", f"BE {bl / ck * 100:.0f}%", delta_color="off")
    m2.metric("Băng thông chiều xuống", f"{bx:.0f} s", f"BE {bx / ck * 100:.0f}%", delta_color="off")
    m3.metric("Chu kỳ", f"{ck} s")
    st.plotly_chart(bieu_do_khong_gian(o, ck, xanh, tieu_de=PHUONG_AN[pa]["ten"]), width="stretch")
    if pa == "V":
        st.caption("V vẽ với 25 s xanh bảo đảm mỗi chu kỳ (50 s); khi đường ngang vắng, trục chính còn xanh lâu hơn.")
    st.caption("Phương án S không có biểu đồ vì mỗi nút tự đổi chu kỳ liên tục.")


# ============================================================================
# 6. TỰ CHỈNH OFFSET
# ============================================================================
elif trang == "Tự chỉnh offset":
    st.title("Tự chỉnh offset")
    st.markdown("Kéo thanh trượt để thay đổi offset, chu kỳ, tốc độ – băng thông và biểu đồ cập nhật ngay. "
                "Dùng để minh họa lý thuyết làn sóng xanh.")
    if "ck" not in st.session_state:
        st.session_state.update(ck=90, xanh=42, v=40, oB=36, oC=9, oD=22)
    c = st.columns(4)
    for col, (ten, o) in zip(c, [("Không phối hợp", {"B": 0, "C": 0, "D": 0}),
                                 ("Sóng xanh một chiều (B)", {"B": 36, "C": 99 % 90, "D": 112 % 90}),
                                 ("Tối ưu hai chiều (C – KB2)", offset_cua("C", "kb2_trung_binh")[0])]):
        if col.button(f"Nạp: {ten}"):
            st.session_state.update(ck=90, xanh=42, v=40, oB=o["B"] % 90, oC=o["C"] % 90, oD=o["D"] % 90)
    if c[3].button("Nạp: Sóng xanh chiều xuống"):
        v = 40 / 3.6
        st.session_state.update(ck=90, xanh=42, v=40, oB=round((VI_TRI["D"] - VI_TRI["B"]) / v - VI_TRI["D"] / v) % 90,
                                oC=round((VI_TRI["D"] - VI_TRI["C"]) / v - VI_TRI["D"] / v) % 90,
                                oD=round(-VI_TRI["D"] / v) % 90)
    c1, c2, c3 = st.columns(3)
    ck = c1.slider("Chu kỳ (s)", 40, 150, key="ck", step=5)
    st.session_state["xanh"] = min(max(st.session_state["xanh"], 10), ck - 16)
    xanh = c2.slider("Xanh trục chính (s, chưa gồm 3 s vàng)", 10, ck - 16, key="xanh")
    v_kmh = c3.slider("Tốc độ thiết kế (km/h)", 20, 60, key="v")
    d1, d2, d3 = st.columns(3)
    for k in ("oB", "oC", "oD"):
        st.session_state[k] = min(st.session_state[k], ck - 1)
    oB = d1.slider("Offset nút B – Nguyễn Văn Lạc (s)", 0, ck - 1, key="oB")
    oC = d2.slider("Offset nút C – Hàng Xanh (s)", 0, ck - 1, key="oC")
    oD = d3.slider("Offset nút D – Bạch Đằng (s)", 0, ck - 1, key="oD")
    o = {"A": 0, "B": oB, "C": oC, "D": oD}
    v = v_kmh / 3.6
    bl, _ = bang_thong(o, ck, xanh + 3, v, "len"); bx, _ = bang_thong(o, ck, xanh + 3, v, "xuong")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Băng thông lên", f"{bl:.0f} s"); m2.metric("Băng thông xuống", f"{bx:.0f} s")
    m3.metric("Hiệu quả BE lên / xuống", f"{bl / ck * 100:.0f}% / {bx / ck * 100:.0f}%")
    m4.metric("Offset lý thuyết (L/V) cho B, C, D",
              " / ".join(str(round(VI_TRI[n] / v) % ck) for n in "BCD"))
    st.plotly_chart(bieu_do_khong_gian(o, ck, xanh, v, tieu_de="Biểu đồ theo offset đang chỉnh"), width="stretch")
    st.caption("Gợi ý thử: đặt chu kỳ 72 s – thời gian chạy A→B (36 s) bằng đúng nửa chu kỳ – rồi cho B lệch A nửa chu kỳ "
               "để thấy phối hợp luân phiên có lợi cho cả hai chiều.")


# ============================================================================
# 7. CHẠY LẠI ĐÁNH GIÁ
# ============================================================================
elif trang == "Chạy lại đánh giá":
    st.title("Chạy lại đánh giá")
    st.markdown("Chạy lại `danh_gia_tat_ca.py`: mỗi phương án đã chọn × 4 kịch bản + mức 1.700 xe/h, mỗi tổ hợp 5 lần "
                "(mức 1.700: 3 lần). Kết quả ghi đè `ket_qua_5_phuong_an.json` và các trang khác tự cập nhật.")
    st.warning("Có thể mất **từ vài phút đến hơn nửa giờ** tùy máy. Cài thêm `pip install libsumo` sẽ nhanh hơn nhiều. "
               "Phương án C và V dùng offset đã tối ưu sẵn; muốn tối ưu lại hãy chạy toi_uu_offset_C.py / toi_uu_offset_V.py.")
    chon = st.multiselect("Phương án cần chạy lại", list(PHUONG_AN), default=["V"],
                          format_func=lambda p: PHUONG_AN[p]["ten"])
    if st.button("▶️ Bắt đầu chạy", type="primary", disabled=not chon):
        tong = len(chon) * len(KICH_BAN)
        tien_do = st.progress(0.0, text="Đang khởi động…")
        nhat_ky = st.empty(); dong = []
        p = subprocess.Popen([sys.executable, "-u", "danh_gia_tat_ca.py", "".join(chon)], cwd=str(XVNT),
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                             errors="replace")
        xong = 0
        for line in p.stdout:
            line = line.rstrip()
            if not line or "Warning" in line:
                continue
            dong.append(line[:160])
            if line.split(" ")[0] in KICH_BAN:
                xong += 1
                tien_do.progress(min(xong / tong, 1.0), text=f"Đã xong {xong}/{tong} tổ hợp")
            nhat_ky.code("\n".join(dong[-12:]))
        p.wait()
        if p.returncode == 0:
            st.cache_data.clear()
            st.success("Đã chạy xong và cập nhật kết quả.")
        else:
            st.error("Chạy bị lỗi – xem nhật ký phía trên.")


# ============================================================================
# 8. THUẬT NGỮ
# ============================================================================
elif trang == "Thuật ngữ":
    st.title("Thuật ngữ")
    TU = {
        "Chu kỳ": "Thời gian để đèn đi hết một vòng các pha (ở đây 90 s cho đèn cố định, 50 s cho phương án V).",
        "Pha": "Khoảng thời gian một nhóm hướng được xanh. Mỗi nút có 2 pha: trục chính và đường ngang.",
        "Xanh có hiệu": "Phần thời gian xe thực sự qua được nút, gồm xanh và vàng (42 + 3 = 45 s).",
        "Offset": "Độ lệch thời điểm bắt đầu xanh của một nút so với nút A.",
        "Làn sóng xanh": "Cài offset sao cho xe chạy đúng tốc độ thiết kế gặp xanh liên tiếp qua các nút.",
        "Băng thông xanh (BW)": "Độ dài khoảng thời gian mà xe xuất phát trong đó sẽ qua hết các nút không gặp đỏ.",
        "Hiệu quả băng thông (BE)": "BW / chu kỳ × 100%.",
        "Phối hợp luân phiên": "Hai nút xanh xen kẽ (offset ≈ nửa chu kỳ); có lợi cho cả hai chiều khi thời gian chạy "
                               "giữa hai nút ≈ nửa chu kỳ.",
        "Khả năng thông hành": "Số xe tối đa qua được một hướng trong 1 giờ.",
        "Đèn kích hoạt (actuated)": "Đèn tự kéo dài xanh khi còn xe tới, chuyển pha sớm khi hết xe.",
        "Vòng từ (inductive loop)": "Cuộn dây chôn dưới mặt đường; xe đi qua làm thay đổi từ trường nên bộ điều khiển biết có xe. "
                                    "Trong SUMO là đầu dò E1 (inductionLoop).",
        "Bán kích hoạt có phối hợp": "Trục chính giữ chu kỳ và offset chung (làn sóng xanh), chỉ đường ngang có vòng từ; "
                                     "đường ngang chỉ xanh khi có xe và trả thời gian thừa cho trục chính.",
        "Điểm nhường": "Mốc trong chu kỳ mà từ đó trục chính được phép nhường xanh cho đường ngang (phương án V: giây 25).",
        "Xe con quy đổi (PCU)": "Đơn vị quy đổi các loại xe về ô tô con; mô hình chỉ có ô tô nên lưu lượng hiểu là xe con quy đổi.",
        "SUMO / TraCI": "SUMO: phần mềm mô phỏng giao thông. TraCI: cách để Python điều khiển SUMO khi đang chạy.",
    }
    tim = st.text_input("Tìm thuật ngữ", placeholder="offset")
    for k, v in TU.items():
        if tim.lower() in (k + v).lower():
            st.markdown(f"**{k}** – {v}")
