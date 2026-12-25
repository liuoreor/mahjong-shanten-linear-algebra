"""第4.1節：與 mahjong 套件比對。"""
from collections import Counter

import numpy as np
from mahjong.shanten import Shanten

from mahjong_shanten import discard_analysis, parse_hand, remaining, shanten


def ref_shanten(x):
    """套件的一般和牌型向聽數，不含七對子與國士無雙。"""
    return Shanten.calculate_shanten_for_regular_hand([int(t) for t in x])


rng = np.random.default_rng(2026)
wall = np.repeat(np.arange(34), 4)


def random_hand(n, biased):
    if biased:
        suits = rng.choice(4, size=rng.integers(1, 3), replace=False)
        pool = np.array([i for i in wall if (i // 9 if i < 27 else 3) in suits])
    else:
        pool = wall
    return np.bincount(rng.choice(pool, n, replace=False), minlength=34)


if __name__ == "__main__":
    # 第一項：向聽數比對，100 手
    mismatch, dist = [], Counter()
    for k in range(100):
        x = random_hand(14 if k % 2 == 0 else 13, biased=(k >= 50))
        a, b = shanten(x), ref_shanten(x)
        dist[a] += 1
        if a != b:
            mismatch.append((x, a, b))
    print("向聽數分布：", dict(sorted(dist.items())))
    print("不一致：", len(mismatch), "筆")

    # 空聽
    x = parse_hand("5555m234567p789s")
    print("特例：本報告", shanten(x), "，套件", ref_shanten(x))

    # 第二項：有效牌矩陣 E 比對，10 手 14 張牌
    diff, checked = 0, 0
    while checked < 10:
        x = random_hand(14, biased=True)
        if shanten(x) == -1:
            continue
        r = remaining(x, np.zeros(34, dtype=int))
        diff += int((discard_analysis(x, r)[2] != discard_analysis(x, r, f=ref_shanten)[2]).sum())
        checked += 1
    print("進張矩陣 E 不同的元素個數：", diff)

    # 和牌範例
    h = parse_hand("123m234456p789s55z")
    print("和牌範例：本報告", shanten(h), "，套件", ref_shanten(h))
