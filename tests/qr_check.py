"""QRコードの 読みとり 検証(テスト用)。

キットの QR 生成器(AppUI.qr)が 作った 白黒の ます目を、
規格の 手順を 逆に たどって 読み、次を たしかめる:
  - 位置検出パターン・タイミングパターンが 正しい 場所に ある
  - 形式情報(誤り訂正レベル + マスク)の BCH 符号が 正しく、2か所が 一致する
  - 型番情報(7以上)の BCH 符号が 正しい
  - 各ブロックが リード・ソロモン符号として 正しい(シンドロームが 全部 0)
  - データを 読むと 元の 文字列に もどる
"""

# 1ブロックあたりの 誤り訂正語数 と ブロック数(L, M)
ECW = {
    "L": [-1, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    "M": [-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28],
}
NB = {
    "L": [-1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8, 8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25],
    "M": [-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49],
}
# 規格表の「バイトモードで 入る 最大バイト数」(表の 値を そのまま 書いたもの)
BYTE_CAPACITY = {
    ("L", 1): 17, ("M", 1): 14, ("L", 2): 32, ("M", 2): 26, ("L", 3): 53, ("M", 3): 42,
    ("L", 4): 78, ("M", 4): 62, ("L", 5): 106, ("M", 5): 84, ("L", 7): 154, ("M", 7): 122,
    ("L", 10): 271, ("M", 10): 213, ("L", 15): 520, ("M", 15): 412, ("L", 20): 858, ("M", 20): 666,
    ("L", 40): 2953, ("M", 40): 2331,
}

# GF(256) 原始多項式 0x11D
EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def raw_modules(v):
    r = (16 * v + 128) * v + 64
    if v >= 2:
        na = v // 7 + 2
        r -= (25 * na - 10) * na - 55
        if v >= 7:
            r -= 36
    return r


def data_codewords(v, e):
    return raw_modules(v) // 8 - ECW[e][v] * NB[e][v]


def byte_capacity(v, e):
    cc = 8 if v < 10 else 16
    return (data_codewords(v, e) * 8 - 4 - cc) // 8


def check_tables():
    bad = []
    for (e, v), cap in BYTE_CAPACITY.items():
        if byte_capacity(v, e) != cap:
            bad.append((e, v, byte_capacity(v, e), cap))
    return bad


def bch_ok(value, nbits_data, gen, gen_deg):
    rem = value
    for i in range(nbits_data + gen_deg - 1, gen_deg - 1, -1):
        if rem & (1 << i):
            rem ^= gen << (i - gen_deg)
    return rem == 0


def align_positions(v):
    if v == 1:
        return []
    na = v // 7 + 2
    size = v * 4 + 17
    step = 26 if v == 32 else ((v * 4 + na * 2 + 1) // (na * 2 - 2)) * 2
    pos = [6]
    p = size - 7
    tail = []
    while len(tail) < na - 1:
        tail.insert(0, p)
        p -= step
    return pos + tail


def decode(rows):
    """白黒の ます目(rows[y][x] = 0/1)を 読んで (文字列, 情報) を かえす。おかしければ 例外。"""
    size = len(rows)
    assert all(len(r) == size for r in rows), "正方形でない"
    v = (size - 17) // 4
    assert 1 <= v <= 40 and v * 4 + 17 == size, "大きさが おかしい"
    M = lambda x, y: rows[y][x]  # noqa: E731

    # 位置検出パターン
    for cx, cy in ((3, 3), (size - 4, 3), (3, size - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < size and 0 <= y < size:
                    d = max(abs(dx), abs(dy))
                    want = 0 if d in (2, 4) else 1
                    assert M(x, y) == want, f"位置検出パターンが ちがう ({x},{y})"
    for i in range(8, size - 8):
        assert M(i, 6) == (1 if i % 2 == 0 else 0), "タイミング(よこ)"
        assert M(6, i) == (1 if i % 2 == 0 else 0), "タイミング(たて)"
    assert M(8, size - 8) == 1, "ダークモジュール"

    # 形式情報(2か所)
    def bits_to_int(bs):
        return sum(b << i for i, b in enumerate(bs))
    a = [M(8, i) for i in range(6)] + [M(8, 7), M(8, 8), M(7, 8)] + [M(14 - i, 8) for i in range(9, 15)]
    b = [M(size - 1 - i, 8) for i in range(8)] + [M(8, size - 15 + i) for i in range(8, 15)]
    fa, fb = bits_to_int(a), bits_to_int(b)
    assert fa == fb, "形式情報の 2か所が 一致しない"
    f = fa ^ 0x5412
    assert bch_ok(f, 5, 0x537, 10), "形式情報の BCH が おかしい"
    ecl = {1: "L", 0: "M", 3: "Q", 2: "H"}[f >> 13]
    mask = (f >> 10) & 7
    assert ecl in ("L", "M"), "L/M 以外"

    # 型番情報
    if v >= 7:
        vb = 0
        for i in range(18):
            x, y = size - 11 + i % 3, i // 3
            assert M(x, y) == M(y, x), "型番情報の 2か所が 一致しない"
            vb |= M(x, y) << i
        assert vb >> 12 == v, "型番が ちがう"
        assert bch_ok(vb, 6, 0x1F25, 12), "型番情報の BCH が おかしい"

    # 機能パターンの 場所
    fn = [[False] * size for _ in range(size)]
    for y in range(size):
        for x in range(size):
            if (x < 9 and y < 9) or (x >= size - 8 and y < 9) or (x < 9 and y >= size - 8):
                fn[y][x] = True
            if x == 6 or y == 6:
                fn[y][x] = True
    al = align_positions(v)
    for i, ax in enumerate(al):
        for j, ay in enumerate(al):
            if (i == 0 and j == 0) or (i == 0 and j == len(al) - 1) or (i == len(al) - 1 and j == 0):
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    fn[ay + dy][ax + dx] = True
                    want = 0 if max(abs(dx), abs(dy)) == 1 else 1
                    assert M(ax + dx, ay + dy) == want, "位置合わせパターンが ちがう"
    if v >= 7:
        for i in range(18):
            fn[i // 3][size - 11 + i % 3] = True
            fn[size - 11 + i % 3][i // 3] = True

    def masked(x, y):
        return [
            (x + y) % 2 == 0, y % 2 == 0, x % 3 == 0, (x + y) % 3 == 0,
            (x // 3 + y // 2) % 2 == 0, (x * y) % 2 + (x * y) % 3 == 0,
            ((x * y) % 2 + (x * y) % 3) % 2 == 0, ((x + y) % 2 + (x * y) % 3) % 2 == 0,
        ][mask]

    bits = []
    right = size - 1
    while right >= 1:
        if right == 6:
            right = 5
        for vert in range(size):
            for j in range(2):
                x = right - j
                up = ((right + 1) & 2) == 0
                y = size - 1 - vert if up else vert
                if not fn[y][x]:
                    bits.append(M(x, y) ^ (1 if masked(x, y) else 0))
        right -= 2
    nraw = raw_modules(v) // 8
    cw = [sum(bits[i * 8 + k] << (7 - k) for k in range(8)) for i in range(nraw)]

    # ならべかえを もどす
    nb, ecw = NB[ecl][v], ECW[ecl][v]
    nshort = nb - nraw % nb
    short = nraw // nb
    lens = [short + (0 if i < nshort else 1) for i in range(nb)]
    blocks = [[] for _ in range(nb)]
    k = 0
    # 短いブロックは データの 最後の 列(short - ecw)を もたない
    for i in range(short + 1):
        for j in range(nb):
            if i == short - ecw and j < nshort:
                continue
            blocks[j].append(cw[k])
            k += 1
    assert [len(b) for b in blocks] == lens
    assert k == nraw
    data = []
    for blk in blocks:
        # シンドローム: blk(α^i) == 0 (i = 0..ecw-1)
        for i in range(ecw):
            s = 0
            for c in blk:
                s = (EXP[LOG[s] + i] if s else 0) ^ c
            assert s == 0, "リード・ソロモンの 検査に 失敗"
        data += blk[:len(blk) - ecw]

    # データを 読む
    bs = [(byte >> (7 - i)) & 1 for byte in data for i in range(8)]
    pos = 0

    def take(n):
        nonlocal pos
        val = 0
        for _ in range(n):
            val = (val << 1) | bs[pos]
            pos += 1
        return val
    assert take(4) == 4, "バイトモードでない"
    n = take(8 if v < 10 else 16)
    out = bytes(take(8) for _ in range(n))
    return out.decode("utf-8"), {"version": v, "ecl": ecl, "mask": mask}
