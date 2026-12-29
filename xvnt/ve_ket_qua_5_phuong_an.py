# -*- coding: utf-8 -*-
"""Ve 2 bieu do: (1) thoi gian cho trung binh moi xe (ke ca cho vao duong) va (2) CO2 trung binh moi xe,
5 phuong an x 4 kich ban. Muc vuot kha nang 1.700 xe/h ghi rieng trong bang (gia tri qua lon)."""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
k = json.load(open("ket_qua_5_phuong_an.json"))
KB = [("kb1_thap_diem", "KB1\nThấp điểm"), ("kb2_trung_binh", "KB2\nTrung bình"),
      ("kb3_cao_diem_chieu", "KB3\nCao điểm lệch chiều"), ("kb4_gan_qua_tai", "KB4\nGần quá tải")]
PA = [("A", "A. Không phối hợp", "#257de0"), ("B", "B. Sóng xanh một chiều", "#f47230"),
      ("C", "C. Tối ưu hai chiều", "#00b894"), ("S", "S. Kích hoạt (SUMO)", "#f2a600"),
      ("V", "V. Bán kích hoạt có phối hợp", "#ee7fac")]


def tb(kb, p, chi_so):
    a = k[f"{kb}|{p}"]; n = sum(v[4] for v in a.values())
    if chi_so == "cho":
        return sum(v[4] * (v[2] + v[3]) for v in a.values()) / n
    return sum(v[4] * v[5] for v in a.values()) / n


fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
x = np.arange(len(KB)); w = 0.16
for ax, (cs, ten, dv) in zip(axs, (("cho", "Thời gian chờ trung bình mỗi xe", "giây"),
                                   ("co2", "CO₂ trung bình mỗi xe", "gam"))):
    for i, (p, nhan, mau) in enumerate(PA):
        v = [tb(kb, p, cs) for kb, _ in KB]
        ax.bar(x + (i - 2) * w, v, w - 0.02, color=mau, label=nhan)
        if p in "SV":
            for xi, vi in zip(x + (i - 2) * w, v):
                ax.text(xi, vi + (0.6 if cs == "cho" else 3), f"{vi:.0f}", ha="center", va="bottom", fontsize=7.5, color="#444")
    ax.set_title(f"{ten} ({dv})", fontsize=10.5, loc="left")
    ax.set_xticks(x); ax.set_xticklabels([n for _, n in KB], fontsize=8.5)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#e5e5e5", lw=0.6); ax.set_axisbelow(True); ax.tick_params(labelsize=8.5)
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=m) for _, _, m in PA], labels=[n for _, n, _ in PA],
           loc="upper center", ncol=5, frameon=False, fontsize=9)
plt.tight_layout(rect=(0, 0, 1, 0.92))
plt.savefig("bieu_do_5_phuong_an.png", dpi=130)
print("ok")
