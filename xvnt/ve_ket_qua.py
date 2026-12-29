# -*- coding: utf-8 -*-
"""Ve bieu do so sanh thoi gian cho trung binh: 4 kich ban x 3 phuong an, 2 chieu truc chinh."""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
kq = json.load(open("ket_qua_4_kich_ban.json"))
KB = [("kb1_thap_diem", "KB1\nThấp điểm"), ("kb2_trung_binh", "KB2\nTrung bình"),
      ("kb3_cao_diem_chieu", "KB3\nCao điểm lệch chiều"), ("kb4_gan_qua_tai", "KB4\nGần quá tải")]
PA = [("A", "A. Không phối hợp", "#257de0"), ("B", "B. Sóng xanh một chiều", "#f47230"), ("C", "C. Tối ưu hai chiều", "#00b894")]
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
x = np.arange(len(KB)); w = 0.26
for ax, (g, ten) in zip(axs, (("di_AD", "Chiều lên Bạch Đằng (A→D)"), ("ve_DA", "Chiều về Phan Văn Hân (D→A)"))):
    for i, (pa, nhan, mau) in enumerate(PA):
        v = [kq[f"{k}|{pa}"]["ket_qua"][g][2] for k, _ in KB]
        b = ax.bar(x + (i - 1) * w, v, w - 0.03, color=mau, label=nhan)
        for xi, vi in zip(x + (i - 1) * w, v):
            ax.text(xi, vi + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=7.5, color="#444")
    ax.set_title(ten, fontsize=10.5, loc="left")
    ax.set_xticks(x); ax.set_xticklabels([n for _, n in KB], fontsize=8.5)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#e5e5e5", lw=0.6); ax.set_axisbelow(True); ax.tick_params(labelsize=8.5)
axs[0].set_ylabel("Thời gian chờ trung bình mỗi xe (s)", fontsize=9)
fig.legend(handles=axs[0].containers and [plt.Rectangle((0, 0), 1, 1, color=m) for _, _, m in PA],
           labels=[n for _, n, _ in PA], loc="upper center", ncol=3, frameon=False, fontsize=9)
plt.tight_layout(rect=(0, 0, 1, 0.92))
plt.savefig("bieu_do_ket_qua_4_kich_ban.png", dpi=130)
print("ok")
