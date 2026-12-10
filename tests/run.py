#!/usr/bin/env python3
"""tests/ の シナリオを ぜんぶ 走らせる。

    python3 tests/run.py               # ぜんぶ
    python3 tests/run.py -k profile    # 名前に profile を ふくむ ものだけ
    python3 tests/run.py tests/test_kit.py

静的サーバは 自動で 立てる(8000番が 動いていれば それを つかう)。
"""
import argparse
import importlib.util
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness  # noqa: E402
import pwkit  # noqa: E402  (harness が tools/ を path に 入れている)

from playwright.sync_api import sync_playwright  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("-k", default="", help="シナリオ名に ふくまれる 文字で しぼる")
    a = ap.parse_args(argv)
    files = [Path(f).resolve() for f in a.files] or sorted(HERE.glob("test_*.py"))
    for f in files:
        load(f)
    scs = [s for s in harness.SCENARIOS if a.k.lower() in (s["name"] + s["module"]).lower()]
    if not scs:
        print("シナリオが ありません")
        return 1
    base = pwkit.ensure_server()
    t0 = time.time()
    fails = 0
    with sync_playwright() as p:
        browser = pwkit.launch(p, args=["--use-fake-device-for-media-stream",
                                        "--use-fake-ui-for-media-stream",
                                        "--autoplay-policy=no-user-gesture-required"])
        cur = None
        for sc in scs:
            if sc["module"] != cur:
                cur = sc["module"]
                print(f"\n[{cur}]")
            ok, msg, dt = harness.run_one(browser, base, sc)
            print(f"  {'✓' if ok else '✗'} {sc['name']}  ({dt:.1f}s)")
            if not ok:
                fails += 1
                print("      → " + msg.replace("\n", "\n        "))
        browser.close()
    n = len(scs)
    print(f"\n{n - fails}/{n} 合格  ({time.time() - t0:.0f}秒)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
