"""QRコードの 第三者検証(テスト用)。

tests/qr_check.py は 生成器(AppUI.qr)と 同じ 作者が 書いた 読みとり器なので、
ここでは それとは 別に、次の 3つで たしかめる。

 (a) 公開されている 既知の テストベクタ
     ・ISO/IEC 18004 の 付録 I の 例 "01234567"(1-M、数字モード)の データ語 → 誤り訂正語
     ・広く 引用される "HELLO WORLD"(1-M、英数字モード)の データ語 → 誤り訂正語
     キットは バイトモードしか ないので、この 2つは「誤り訂正語の 計算」だけを、
     ここに 新しく 書いた 素朴な 多項式の わり算(rs_naive)で 突き合わせる。
     そのうえで、キットの 1ブロックの 型番(1-L/1-M/2-L/2-M/3-L/3-M)の ます目から
     ここに 新しく 書いた 読みとり(read_single_block)で 符号語を 取りだし、
     データ語が バイトモードの 規則どおり か、誤り訂正語が rs_naive と 同じ か を 見る。
 (b) 形式情報(15ビット)・型番情報(18ビット)の BCH 符号を、規格の 表の 値(下に 書き写した もの)と
     素朴な 多項式の わり算の 両方で たしかめ、キットの ます目に 書かれた 値とも くらべる。
 (c) このマシンに もとから ある 別の 実装(npm に 同梱の qrcode-terminal が もつ
     Kazuhiko Arase 氏の QRCode for JavaScript)で 同じ 文字列・型番・レベル・マスクの ます目を 作り、
     1ます残らず 同じか くらべる(tests/test_kit.py。見つからない 環境では とばす)。
"""
import glob
import json
import os
import subprocess

# ---------------- GF(256)(原始多項式 x^8+x^4+x^3+x^2+1 = 0x11D) ----------------
def _gf_mul(a, b):
    """表を つかわない 素朴な かけ算(シフトと xor)"""
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11D
        b >>= 1
    return r


def _gf_pow2(n):
    r = 1
    for _ in range(n):
        r = _gf_mul(r, 2)
    return r


def rs_generator(n):
    """g(x) = (x - α^0)(x - α^1)…(x - α^(n-1))。係数は 次数の 高い 順"""
    g = [1]
    for i in range(n):
        a = _gf_pow2(i)
        out = [0] * (len(g) + 1)
        for j, c in enumerate(g):
            out[j] ^= c                    # c * x
            out[j + 1] ^= _gf_mul(c, a)    # c * α^i (GF(2^8) では - は +)
        g = out
    return g


def rs_naive(data, n):
    """data(x) * x^n を g(x) で わった あまり(= 誤り訂正語 n 個)。筆算そのまま"""
    g = rs_generator(n)
    rem = list(data) + [0] * n
    for i in range(len(data)):
        c = rem[i]
        if c:
            for j, gc in enumerate(g):
                rem[i + j] ^= _gf_mul(gc, c)
    return rem[len(data):]


# ---------------- (a) 公開されている テストベクタ ----------------
ISO_VECTORS = [
    # ISO/IEC 18004:2015 付録 I(1-M, "01234567")
    ("01234567 1-M",
     [0x10, 0x20, 0x0C, 0x56, 0x61, 0x80, 0xEC, 0x11, 0xEC, 0x11, 0xEC, 0x11, 0xEC, 0x11, 0xEC, 0x11],
     [0xA5, 0x24, 0xD4, 0xC1, 0xED, 0x36, 0xC7, 0x87, 0x2C, 0x55]),
    # "HELLO WORLD" 1-M(Thonky の QR チュートリアル などで 広く 引用される 例)
    ("HELLO WORLD 1-M",
     [0x20, 0x5B, 0x0B, 0x78, 0xD1, 0x72, 0xDC, 0x4D, 0x43, 0x40, 0xEC, 0x11, 0xEC, 0x11, 0xEC, 0x11],
     [0xC4, 0x23, 0x27, 0x77, 0xEB, 0xD7, 0xE7, 0xE2, 0x5D, 0x17]),
]

# ---------------- (b) BCH 符号の 表(規格の 表を 書き写した もの) ----------------
# 形式情報: 誤り訂正レベル × マスク 0〜7(マスク 101010000010010 を かけた あと の 15ビット)
FORMAT_TABLE = {
    "L": ["111011111000100", "111001011110011", "111110110101010", "111100010011101",
          "110011000101111", "110001100011000", "110110001000001", "110100101110110"],
    "M": ["101010000010010", "101000100100101", "101111001111100", "101101101001011",
          "100010111111001", "100000011001110", "100111110010111", "100101010100000"],
    "Q": ["011010101011111", "011000001101000", "011111100110001", "011101000000110",
          "010010010110100", "010000110000011", "010111011011010", "010101111101101"],
    "H": ["001011010001001", "001001110111110", "001110011100111", "001100111010000",
          "000011101100010", "000001001010101", "000110100001100", "000100000111011"],
}
# 型番情報(7〜40)の 18ビット
VERSION_TABLE = {
    7: 0x07C94, 8: 0x085BC, 9: 0x09A99, 10: 0x0A4D3, 11: 0x0BBF6, 12: 0x0C762, 13: 0x0D847, 14: 0x0E60D,
    15: 0x0F928, 16: 0x10B78, 17: 0x1145D, 18: 0x12A17, 19: 0x13532, 20: 0x149A6, 21: 0x15683, 22: 0x168C9,
    23: 0x177EC, 24: 0x18EC4, 25: 0x191E1, 26: 0x1AFAB, 27: 0x1B08E, 28: 0x1CC1A, 29: 0x1D33F, 30: 0x1ED75,
    31: 0x1F250, 32: 0x209D5, 33: 0x216F0, 34: 0x228BA, 35: 0x2379F, 36: 0x24B0B, 37: 0x2542E, 38: 0x26A64,
    39: 0x27541, 40: 0x28C69,
}
ECL_BITS = {"L": 0b01, "M": 0b00, "Q": 0b11, "H": 0b10}


def _poly_mod2(value, nbits_value, gen, gen_deg):
    """GF(2) の 多項式の あまり(筆算)"""
    v = value << gen_deg
    for i in range(nbits_value + gen_deg - 1, gen_deg - 1, -1):
        if v >> i & 1:
            v ^= gen << (i - gen_deg)
    return v


def bch_format(ecl, mask):
    d = ECL_BITS[ecl] << 3 | mask
    return format((d << 10 | _poly_mod2(d, 5, 0b10100110111, 10)) ^ 0b101010000010010, "015b")


def bch_version(v):
    return v << 12 | _poly_mod2(v, 6, 0b1111100100101, 12)


def check_tables():
    """表の 値と 素朴な 計算が 一致しない ものを かえす"""
    bad = []
    for name, data, ec in ISO_VECTORS:
        got = rs_naive(data, len(ec))
        if got != ec:
            bad.append(f"RS {name}: {got}")
    for ecl, row in FORMAT_TABLE.items():
        for m, s in enumerate(row):
            if bch_format(ecl, m) != s:
                bad.append(f"format {ecl}{m}: {bch_format(ecl, m)} != {s}")
    for v, x in VERSION_TABLE.items():
        if bch_version(v) != x:
            bad.append(f"version {v}: {bch_version(v):05X} != {x:05X}")
    return bad


# ---------------- ます目から 読む(qr_check.py とは 別に 書いた もの) ----------------
def format_bits_topleft(rows):
    """規格の 図どおり: ビット i(0=最下位)の 位置"""
    pos = {}
    for i in range(6):
        pos[i] = (8, i)          # 列8, 行0..5 が ビット 0..5
    pos[6] = (8, 7)
    pos[7] = (8, 8)
    pos[8] = (7, 8)
    for i in range(9, 15):
        pos[i] = (14 - i, 8)
    return "".join(str(rows[pos[i][1]][pos[i][0]]) for i in range(14, -1, -1))


def format_bits_other(rows):
    n = len(rows)
    pos = {}
    for i in range(8):
        pos[i] = (n - 1 - i, 8)        # 行8, 右から
    for i in range(8, 15):
        pos[i] = (8, n - 15 + i)       # 列8, 下の 7ます
    return "".join(str(rows[pos[i][1]][pos[i][0]]) for i in range(14, -1, -1))


def version_bits(rows):
    """右上(6x3)と 左下(3x6)の 18ビット"""
    n = len(rows)
    a = b = 0
    for i in range(18):
        # ビット i は 右上の (列 n-11+i%3, 行 i//3)、左下の (列 i//3, 行 n-11+i%3)
        a |= rows[i // 3][n - 11 + i % 3] << i
        b |= rows[n - 11 + i % 3][i // 3] << i
    return a, b


MASKS = [
    lambda r, c: (r + c) % 2 == 0,
    lambda r, c: r % 2 == 0,
    lambda r, c: c % 3 == 0,
    lambda r, c: (r + c) % 3 == 0,
    lambda r, c: (r // 2 + c // 3) % 2 == 0,
    lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
    lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
    lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
]


def _function_area(v):
    n = 4 * v + 17
    f = [[False] * n for _ in range(n)]

    def box(x0, y0, w, h):
        for y in range(max(0, y0), min(n, y0 + h)):
            for x in range(max(0, x0), min(n, x0 + w)):
                f[y][x] = True
    box(0, 0, 9, 9)            # 左上の 位置検出+分離+形式情報
    box(n - 8, 0, 8, 9)        # 右上
    box(0, n - 8, 9, 8)        # 左下
    for i in range(n):         # タイミング
        f[6][i] = f[i][6] = True
    if v >= 2:                 # 1ブロックの 型番(2〜6)は 位置合わせパターン 1つ(右下)
        c = n - 7
        box(c - 2, c - 2, 5, 5)
    return f


def read_single_block(rows, v, mask):
    """型番 1〜6 の ます目から 符号語を じゅんに 読む(ジグザグ)"""
    n = len(rows)
    f = _function_area(v)
    bits = []
    x = n - 1
    up = True
    while x > 0:
        if x == 6:
            x -= 1
        ys = range(n - 1, -1, -1) if up else range(n)
        for y in ys:
            for dx in (0, 1):
                c = x - dx
                if not f[y][c]:
                    b = rows[y][c] ^ (1 if MASKS[mask](y, c) else 0)
                    bits.append(b)
        up = not up
        x -= 2
    cw = []
    for i in range(0, len(bits) - 7, 8):
        cw.append(int("".join(str(b) for b in bits[i:i + 8]), 2))
    return cw


def byte_mode_data(text_bytes, ndata):
    """バイトモードの データ語を 規格の 手順で 組む(ここで 独立に 書いた もの。型番 1〜9)"""
    bits = "0100" + format(len(text_bytes), "08b") + "".join(format(b, "08b") for b in text_bytes)
    cap = ndata * 8
    bits += "0" * min(4, cap - len(bits))
    bits += "0" * ((8 - len(bits) % 8) % 8)
    out = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    pads = [0xEC, 0x11]
    while len(out) < ndata:
        out.append(pads[(len(out) - len(bits) // 8) % 2])
    return out


# 1ブロックの 型番: (型番, レベル) → (データ語数, 誤り訂正語数)(規格の 表 7)
SINGLE_BLOCK = {(1, "L"): (19, 7), (1, "M"): (16, 10), (2, "L"): (34, 10), (2, "M"): (28, 16),
                (3, "L"): (55, 15), (3, "M"): (44, 26), (4, "L"): (80, 20), (5, "L"): (108, 26)}


# ---------------- (c) 別の 実装(Arase 氏の QRCode for JavaScript)----------------
def find_arase():
    """npm に 同梱の qrcode-terminal の QRCode(MIT)。無ければ None"""
    pats = ["/opt/node*/lib/node_modules/npm/node_modules/qrcode-terminal/vendor/QRCode/index.js",
            "/usr/lib/node_modules/npm/node_modules/qrcode-terminal/vendor/QRCode/index.js",
            "/usr/local/lib/node_modules/npm/node_modules/qrcode-terminal/vendor/QRCode/index.js"]
    try:
        root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=20).stdout.strip()
        if root:
            pats.insert(0, os.path.join(root, "npm/node_modules/qrcode-terminal/vendor/QRCode/index.js"))
    except Exception:  # noqa: BLE001
        pass
    for p in pats:
        hits = sorted(glob.glob(p))
        if hits:
            return hits[-1]
    return None


ARASE_JS = r"""
const QRCode = require(process.argv[process.argv.length - 1]);
const ECL = { L: 1, M: 0, Q: 3, H: 2 };
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = cases.map(c => {
  const q = new QRCode(c.version, ECL[c.ecl]);
  // UTF-8 の バイト列を 1文字 = 1バイト の 文字列に して わたす(この 実装は charCodeAt を そのまま 書く)
  q.addData(Buffer.from(c.text, 'utf8').toString('latin1'));
  q.makeImpl(false, c.mask);
  return q.modules.map(r => r.map(b => b ? 1 : 0));
});
process.stdout.write(JSON.stringify(out));
"""


def arase_matrices(lib, cases):
    r = subprocess.run(["node", "-e", ARASE_JS, lib], input=json.dumps(cases),
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[:500])
    return json.loads(r.stdout)
