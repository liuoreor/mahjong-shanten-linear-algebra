"""其他輔助檢查：A 的性質、和牌拆法、七對子比較、計時。"""
import time

import matplotlib.pyplot as plt
import numpy as np
from mahjong.shanten import Shanten

from mahjong_shanten import (A, block_best, discard_analysis, names, parse_hand,
                             remaining, shanten, show, winning_decompositions)
from verify import ref_shanten

# --- 面子矩陣 A 的性質 ---
blocks = [(0, 9, 0, 16), (9, 18, 16, 32), (18, 27, 32, 48), (27, 34, 48, 55)]
mask = np.zeros(A.shape, dtype=bool)
for r0, r1, c0, c1 in blocks:
    mask[r0:r1, c0:c1] = True
print("A 的形狀：", A.shape)
print("非零元素個數：", np.count_nonzero(A))
print("每欄總和皆為 3：", bool((A.sum(axis=0) == 3).all()))
print("區塊對角檢查：", bool((A[~mask] == 0).all()))

# --- 和牌拆法：x = A c + 2 e_j ---
x = parse_hand("123m234456p789s55z")
for c, j in winning_decompositions(x):
    print("面子：", show(c), "，欄編號：", np.nonzero(c)[0].tolist(), "，雀頭編號：", j)

# --- 七對子比較 ---
hand = "1133m2255p4466s7z"
x = parse_hand(hand)
print("手牌", hand, "，", x.sum(), "張")
print("本報告（一般和牌型）：", shanten(x))
print("套件（一般和牌型）：", ref_shanten(x))
print("套件（含七對子、國士無雙）：", Shanten.calculate_shanten(x.tolist()))

# --- 計時 ---
for h in ["556m55678p123346s", "12367m3444p12235s", "335m22356p345567s"]:
    block_best.cache_clear()
    x = parse_hand(h)
    r = remaining(x, np.zeros(34, dtype=int))
    t0 = time.perf_counter()
    discard_analysis(x, r)
    print(h, f"{time.perf_counter() - t0:.2f} 秒")

# --- A 的非零位置圖（存成 A_nonzero.png）---
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "PingFang TC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
fig, ax = plt.subplots(figsize=(8, 5))
ax.spy(A, markersize=5)
for c in (15.5, 31.5, 47.5):
    ax.axvline(c, color="red", linewidth=0.8)
for r in (8.5, 17.5, 26.5):
    ax.axhline(r, color="red", linewidth=0.8)
ax.set_xlabel("面子編號（欄）")
ax.set_ylabel("牌種編號（列）")
ax.set_title("面子矩陣 A 的非零位置")
plt.tight_layout()
plt.savefig("A_nonzero.png", dpi=150)
