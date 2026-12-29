# -*- coding: utf-8 -*-
"""Ve bieu do khong gian - thoi gian (time-space diagram) cho 3 phuong an."""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import tinh_bang_thong as T

XANH, VANG, DO = "#2e9e44", "#f2a600", "#d64541"
LEN, XUONG = "#257de0", "#f47230"
offC = json.load(open("offset_C_4_kich_ban.json"))["kb2_trung_binh"]   # C cua kich ban 2 (trung binh)
PA = [("A. Không phối hợp", {k: 0 for k in "ABCD"}),
      ("B. Sóng xanh một chiều (lên Bạch Đằng)", {"A": 0, "B": 36, "C": 99, "D": 112}),
      ("C. Tối ưu hai chiều (kịch bản 2)", offC)]
TMAX = 270


def ve(ax, ten, off):
    for n in T.NUT:
        y = T.X[n]
        for k in range(-2, TMAX // T.CK + 3):
            b = off[n] + k * T.CK
            for s, d, c in ((b, 42, XANH), (b + 42, 3, VANG), (b + 45, 45, DO)):
                s0, s1 = max(s, 0), min(s + d, TMAX)
                if s1 > s0:
                    ax.plot([s0, s1], [y, y], color=c, lw=6, solid_capstyle="butt")
        ax.text(TMAX + 4, y, f"{n} · {T.TEN[n]}", va="center", fontsize=9)
    kq = T.danh_gia(off)
    L = T.X["D"]; tL = L / T.V
    for bw, t0, mau, chieu in ((kq["BW_len"], kq["t_len"], LEN, "len"), (kq["BW_xuong"], kq["t_xuong"], XUONG, "xuong")):
        if bw <= 0:
            continue
        for k in range(-2, 4):
            a = t0 + k * T.CK
            if chieu == "len":
                poly = [(a, 0), (a + bw, 0), (a + bw + tL, L), (a + tL, L)]
            else:
                poly = [(a, L), (a + bw, L), (a + bw + tL, 0), (a + tL, 0)]
            ax.add_patch(Polygon(poly, closed=True, color=mau, alpha=0.25, lw=0))
    ax.set_title(f"{ten}   —   băng thông lên {kq['BW_len']:.0f} s · xuống {kq['BW_xuong']:.0f} s",
                 fontsize=10.5, loc="left")
    ax.set_xlim(0, TMAX); ax.set_ylim(-60, L + 60)
    ax.set_yticks([T.X[n] for n in T.NUT]); ax.set_yticklabels([f"{T.X[n]} m" for n in T.NUT], fontsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#e5e5e5", lw=0.6); ax.tick_params(labelsize=8)


fig, axs = plt.subplots(3, 1, figsize=(9, 11), sharex=True)
for ax, (ten, off) in zip(axs, PA):
    ve(ax, ten, off)
axs[-1].set_xlabel("Thời gian (s)", fontsize=9)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=XANH, label="Xanh"), Patch(color=VANG, label="Vàng"), Patch(color=DO, label="Đỏ"),
                    Patch(color=LEN, alpha=0.35, label="Dải xanh chiều lên (A→D)"),
                    Patch(color=XUONG, alpha=0.35, label="Dải xanh chiều xuống (D→A)")],
           loc="upper center", ncol=5, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 0.995))
fig.suptitle("Biểu đồ không gian - thời gian · Xô Viết Nghệ Tĩnh · chu kỳ 90 s · V = 40 km/h", y=0.965, fontsize=11.5)
plt.tight_layout(rect=(0, 0, 0.9, 0.95))
plt.savefig("bieu_do_khong_gian_thoi_gian.png", dpi=130)
print("ok")
