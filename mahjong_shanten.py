"""日本麻將牌效率的線性代數模型：核心程式。

牌編號 0～33：萬 0～8、筒 9～17、索 18～26、字牌 27～33（東南西北白發中）。
"""
from functools import lru_cache
from itertools import combinations_with_replacement, product

import numpy as np

OFFSET = {"m": 0, "p": 9, "s": 18, "z": 27}


# ---------- 3.1 手牌向量與剩餘牌向量 ----------
def parse_hand(s):
    """把 '1239m34456p789s55z' 這樣的字串轉成 34 維向量。0 是赤寶牌，仍算 5。"""
    x = np.zeros(34, dtype=int)
    digits = ""
    for ch in s:
        if ch.isdigit():
            digits += ch
        else:
            for d in digits:
                n = 5 if d == "0" else int(d)
                x[OFFSET[ch] + n - 1] += 1
            digits = ""
    return x


def remaining(x, v):
    """剩餘牌向量 r = 4*1 - x - v。"""
    r = 4 - x - v
    assert (r >= 0).all(), "x 與 v 的張數合計超過 4 張"
    return r


def tile_name(i):
    return f"{i % 9 + 1}{'mps'[i // 9]}" if i < 27 else f"{i - 26}z"


# ---------- 3.2 面子矩陣 A ----------
def build_A():
    """34×55 的面子矩陣 A，以及每一欄的名稱。"""
    cols, names = [], []
    for suit, off in (("m", 0), ("p", 9), ("s", 18)):
        for n in range(7):                       # 順子
            c = np.zeros(34, dtype=int)
            c[off + n: off + n + 3] = 1
            cols.append(c)
            names.append(f"{n+1}{n+2}{n+3}{suit}")
        for k in range(9):                       # 刻子
            c = np.zeros(34, dtype=int)
            c[off + k] = 3
            cols.append(c)
            names.append(f"{k+1}{k+1}{k+1}{suit}")
    for k in range(7):                           # 字牌只有刻子
        c = np.zeros(34, dtype=int)
        c[27 + k] = 3
        cols.append(c)
        names.append(f"{k+1}{k+1}{k+1}z")
    return np.stack(cols, axis=1), names


A, names = build_A()
FIRST = [int(np.nonzero(A[:, j])[0][0]) for j in range(A.shape[1])]


def decompositions(y, c=None):
    """列出所有滿足 A c = y 的非負整數 c（可能重複，呼叫端用 set 去重）。"""
    if c is None:
        c = np.zeros(A.shape[1], dtype=int)
    if y.sum() == 0:
        yield c.copy()
        return
    i = int(np.nonzero(y)[0][0])
    for j in range(A.shape[1]):
        if FIRST[j] == i and (A[:, j] <= y).all():
            c[j] += 1
            yield from decompositions(y - A[:, j], c)
            c[j] -= 1


def winning_decompositions(x):
    """x 為 14 張手牌，回傳所有 (c, j)，使 x = A c + 2 e_j。"""
    result = []
    for j in range(34):
        if x[j] >= 2:
            y = x.copy()
            y[j] -= 2
            for c in set(map(tuple, decompositions(y))):
                result.append((np.array(c), j))
    return result


def show(c):
    return [names[k] for k in np.nonzero(c)[0] for _ in range(c[k])]


# ---------- 3.3 向聽數 ----------
SLICE = [slice(0, 9), slice(9, 18), slice(18, 27), slice(27, 34)]
A_BLK = [A[0:9, 0:16], A[9:18, 16:32], A[18:27, 32:48], A[27:34, 48:55]]


@lru_cache(maxsize=None)
def block_best(xb, b):
    """區塊 b 的 f_b(m, q)。xb 是該區塊的牌張數（tuple），回傳 5×2 陣列。"""
    xb = np.array(xb)
    Ab = A_BLK[b]
    cand = [j for j in range(Ab.shape[1]) if (Ab[:, j] * (xb > 0)).any()]
    best = np.zeros((5, 2), dtype=int)
    for m in range(5):
        for combo in combinations_with_replacement(cand, m):
            y = Ab[:, list(combo)].sum(axis=1)
            if (y > 4).any():
                continue
            best[m, 0] = max(best[m, 0], np.minimum(xb, y).sum())
            for j in range(len(xb)):
                if xb[j] > 0 and y[j] + 2 <= 4:
                    yy = y.copy()
                    yy[j] += 2
                    best[m, 1] = max(best[m, 1], np.minimum(xb, yy).sum())
    best = np.maximum.accumulate(best, axis=0)
    best[:, 1] = np.maximum(best[:, 1], best[:, 0])
    return best


def max_overlap(x):
    """M(x)：手牌與和牌向量的最大重疊張數。"""
    f = [block_best(tuple(int(t) for t in x[SLICE[b]]), b) for b in range(4)]
    M = 0
    for ms in product(range(5), repeat=4):
        if sum(ms) > 4:
            continue
        base = [f[b][ms[b], 0] for b in range(4)]
        for b in range(4):
            M = max(M, sum(base) - base[b] + f[b][ms[b], 1])
    return int(M)


def shanten(x):
    """向聽數 σ = 13 - M，13 張與 14 張手牌都適用。"""
    return 13 - max_overlap(x)


# ---------- 3.4 進張與最佳打法 ----------
def discard_analysis(x, r, f=shanten):
    """回傳 σ_i、S、E、進張張數 u、進張種類數 t。f 為向聽數函式。"""
    sigma = np.full(34, 99)
    S = np.full((34, 34), 99)
    for i in np.nonzero(x)[0]:
        x13 = x.copy()
        x13[i] -= 1
        sigma[i] = f(x13)
        for j in range(34):
            x14 = x13.copy()
            x14[j] += 1
            S[i, j] = f(x14)
    E = ((S < sigma[:, None]) & (x > 0)[:, None]).astype(int)
    return sigma, S, E, E @ r, E @ (r > 0).astype(int)


def rank_discards(x, r):
    """依 (σ_i, -u_i) 由小到大排列所有可打的牌。"""
    sigma, S, E, u, t = discard_analysis(x, r)
    rows = [(int(i), int(sigma[i]), int(t[i]), int(u[i])) for i in np.nonzero(x)[0]]
    rows.sort(key=lambda a: (a[1], -a[3]))
    return rows, S, sigma


# ---------- 第4節用的輔助函式 ----------
def analyze(hand, seen="", top=6):
    """列出一手 14 張牌每種打法的結果。"""
    x = parse_hand(hand)
    v = parse_hand(seen) if seen else np.zeros(34, dtype=int)
    r = remaining(x, v)
    sigma, S, E, u, t = discard_analysis(x, r)
    rows = [(int(i), int(sigma[i]), int(t[i]), int(u[i])) for i in np.nonzero(x)[0]]
    rows.sort(key=lambda a: (a[1], -a[3]))
    print(f"手牌 {hand}　已見牌 {seen or '無'}　手牌向聽數 {shanten(x)}")
    print("打出  向聽數  進張種類  進張張數  有效牌（剩餘張數）")
    for i, s, tt, uu in rows[:top]:
        acc = " ".join(f"{tile_name(j)}×{r[j]}" for j in np.nonzero(E[i])[0] if r[j] > 0)
        print(f"{tile_name(i):>4}  {s:>6}  {tt:>8}  {uu:>8}  {acc}")
    return rows


def lookahead(hand, discard, seen=""):
    """打出 discard 後，逐一摸進每種有效牌，列出聽牌的牌與張數。"""
    x = parse_hand(hand)
    v = parse_hand(seen) if seen else np.zeros(34, dtype=int)
    r = remaining(x, v)
    i = int(parse_hand(discard).argmax())
    sigma, S, E, u, t = discard_analysis(x, r)
    print(f"打出 {discard}（進張 {u[i]} 張）")
    total, weight = 0, 0
    for j in np.nonzero(E[i] * (r > 0))[0]:
        x2 = x.copy()
        x2[i] -= 1
        x2[j] += 1
        r2 = r.copy()
        r2[j] -= 1
        sigma2, S2, E2, u2, t2 = discard_analysis(x2, r2)
        k = min(np.nonzero(x2)[0], key=lambda a: (sigma2[a], -u2[a]))
        assert sigma2[k] == 0
        waits = " ".join(f"{tile_name(m)}×{r2[m]}" for m in np.nonzero(E2[k])[0] if r2[m] > 0)
        print(f"  摸進 {tile_name(j)}（剩 {r[j]} 張）→ 打 {tile_name(k)} → 聽 {waits}，共 {u2[k]} 張")
        total += r[j] * u2[k]
        weight += r[j]
    print(f"  依剩餘張數加權的平均聽牌張數：{total / weight:.1f}")
