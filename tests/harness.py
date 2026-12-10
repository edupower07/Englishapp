"""アプリごとの「操作シナリオ」テストの 小さな わくぐみ。

テストの 書き方(tests/test_*.py):

    from harness import scenario

    @scenario("smalltalk: 話題をえらんで 最後まで")
    def _(t):
        t.open("apps/smalltalk.html")
        t.click("#mode-xxx")
        t.expect_no_speech()              # 勝手に しゃべっていない
        t.click_say("#btn-say")           # 🔊 を おすと 1回 しゃべる
        t.check_390()                     # 390px で 横スクロールしない

  ・t.page        … Playwright の page
  ・JSエラーは 自動で あつめ、テストの 最後に 0件か たしかめる
    (わざと 出すときは t.allow_errors())
  ・絵カード画像は ローカルの PictureDictionary に さしかえ(無ければ 404 → 絵文字)
  ・service worker は ふだん 止める(@scenario(..., sw=True) で 有効)
  ・マイクは にせもの(fake device)。@scenario(..., mic=True) で 許可ずみに
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import pwkit  # noqa: E402

SCENARIOS = []


class Fail(AssertionError):
    pass


def scenario(name, sw=False, mic=False, width=1280, height=800, images="local"):
    def deco(fn):
        SCENARIOS.append({"name": name, "fn": fn, "sw": sw, "mic": mic,
                          "viewport": {"width": width, "height": height},
                          "images": images, "module": fn.__module__})
        return fn
    return deco


class T:
    """1つの シナリオで つかう 道具"""

    def __init__(self, page, ctx, base):
        self.page = page
        self.ctx = ctx
        self.base = base
        self.errors = []
        self._allow_errors = False
        self.steps = 0
        page.on("pageerror", lambda e: self.errors.append("pageerror: " + str(e)))
        page.on("console", lambda m: self.errors.append("console: " + m.text)
                if m.type == "error" else None)

    # ---------- 基本 ----------
    def url(self, path):
        return f"{self.base}/{path.lstrip('/')}"

    def open(self, path, wait=400):
        # #… だけ ちがう URL へは goto しても 読みなおさないので、いったん 白紙へ
        if self.page.url.split("#")[0] == self.url(path).split("#")[0]:
            self.page.goto("about:blank")
        self.page.goto(self.url(path), wait_until="load")
        self.page.wait_for_timeout(wait)

    def wait(self, ms):
        self.page.wait_for_timeout(ms)

    def js(self, expr, arg=None):
        return self.page.evaluate(expr, arg) if arg is not None else self.page.evaluate(expr)

    def click(self, sel, nth=0, wait=120):
        loc = self.page.locator(sel)
        n = loc.count()
        if n <= nth:
            raise Fail(f"見つからない: {sel} (nth={nth}, {n}件)")
        loc.nth(nth).click(timeout=3000)
        self.steps += 1
        self.page.wait_for_timeout(wait)

    def fill(self, sel, value):
        self.page.fill(sel, value)
        self.page.wait_for_timeout(60)

    def select(self, sel, value):
        self.page.select_option(sel, value)
        self.page.wait_for_timeout(60)

    def visible(self, sel):
        loc = self.page.locator(sel)
        return loc.count() > 0 and loc.first.is_visible()

    def text(self, sel):
        return self.page.locator(sel).first.inner_text()

    def count(self, sel):
        return self.page.locator(sel).count()

    # ---------- たしかめ ----------
    def ok(self, cond, msg):
        if not cond:
            raise Fail(msg)

    def eq(self, a, b, msg=""):
        if a != b:
            raise Fail(f"{msg} 期待={b!r} 実際={a!r}")

    def expect_visible(self, sel):
        self.ok(self.visible(sel), f"見えていない: {sel}")

    def expect_hidden(self, sel):
        self.ok(not self.visible(sel), f"見えてしまっている: {sel}")

    def expect_text(self, sel, part):
        t = self.text(sel)
        self.ok(part in t, f"{sel} に {part!r} がない(実際: {t[:80]!r})")

    # ---------- 発話 ----------
    def spoken(self):
        return self.js("() => window.__speakLog.slice()")

    def spoken_langs(self):
        """発話ごとの 言語(spoken() と 同じ 順)"""
        return self.js("() => (window.__speakLang || []).slice()")

    def reset_speech(self):
        self.js("() => { window.__speakLog.length = 0; if (window.__speakLang) window.__speakLang.length = 0; }")

    def expect_no_speech(self, where=""):
        log = self.spoken()
        self.ok(not log, f"勝手に 発話した{(' (' + where + ')') if where else ''}: {log[:3]}")

    def click_say(self, sel, nth=0, expect=None, at_least=1):
        """🔊 を おして、発話を たしかめる。expect: 期待する 文(の一部) か リスト"""
        self.reset_speech()
        self.click(sel, nth)
        log = self.spoken()
        self.ok(len(log) >= at_least, f"{sel} を おしても 発話しない")
        if expect is not None:
            exp = expect if isinstance(expect, list) else [expect]
            for e in exp:
                self.ok(any(e in s for s in log), f"{e!r} が 発話されていない: {log[:4]}")
        self.reset_speech()
        return log

    # ---------- 見た目 ----------
    def check_390(self):
        vp = self.page.viewport_size
        self.page.set_viewport_size({"width": 390, "height": 780})
        self.page.wait_for_timeout(250)
        over = self.js("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        self.page.set_viewport_size(vp)
        self.page.wait_for_timeout(100)
        self.ok(over <= 1, f"390px幅で {over}px 横にはみ出す")

    def screenshot(self, name):
        out = ROOT / "tests" / "_out"
        out.mkdir(exist_ok=True)
        self.page.screenshot(path=str(out / f"{name}.png"), full_page=True)

    def allow_errors(self):
        self._allow_errors = True

    def real_errors(self):
        return [e for e in self.errors if "favicon" not in e.lower()
                and "ERR_" not in e and "Failed to load resource" not in e]


def run_one(browser, base, sc):
    perms = ["microphone"] if sc["mic"] else []
    ctx = browser.new_context(viewport=sc["viewport"],
                              service_workers="allow" if sc["sw"] else "block",
                              permissions=perms)
    ctx.add_init_script(pwkit.PROBE)
    if not sc["sw"]:
        pwkit.route_images(ctx, sc["images"])
    page = ctx.new_page()
    t = T(page, ctx, base)
    t0 = time.time()
    try:
        sc["fn"](t)
        errs = t.real_errors()
        if errs and not t._allow_errors:
            raise Fail("JSエラー: " + "; ".join(errs[:3]))
        return True, "", time.time() - t0
    except Exception as e:  # noqa: BLE001
        msg = f"{type(e).__name__}: {e}"
        return False, msg[:600], time.time() - t0
    finally:
        ctx.close()
