"""Playwright で アプリを 検査・テストするための 共通の 道具箱。

tools/check_app.py と tests/ の両方から つかう。
  - ブラウザの 実行ファイルを 自動で さがす(環境変数 CHROME_PATH で 上書きできる)
  - 静的サーバを 自動で 立てる(すでに 8000番で 動いていれば それを つかう)
  - speechSynthesis.speak を 見はって 発話を 数える計器(PROBE)
  - 絵カード画像を ローカルの PictureDictionary に さしかえる route
"""
import glob
import http.server
import os
import socket
import socketserver
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 絵カードの ローカル置き場(無ければ 画像は 落として 絵文字フォールバックになる)
PD_IMAGES = Path(os.environ.get("PD_IMAGES", "/home/user/picturedictionary/images"))

# 発話を数える計器。アプリのどのスクリプトより先に入れる
PROBE = """
window.__speakLog = [];
window.__speakLang = [];   // 発話ごとの 言語(u.lang)。__speakLog と 同じ 順
(function(){
  if(!window.speechSynthesis) { window.speechSynthesis = {}; }
  var s = window.speechSynthesis;
  s.speak = function(u){
    try { window.__speakLog.push(String(u && u.text || '')); window.__speakLang.push(String(u && u.lang || '')); } catch(e){}
    // 実際には鳴らさない(ヘッドレスで詰まらせない)
  };
  s.cancel = function(){};
  s.getVoices = s.getVoices || function(){ return []; };
})();
"""


def find_chrome():
    """使える Chromium の 実行ファイルを さがす。None なら Playwright の既定に まかせる。"""
    env = os.environ.get("CHROME_PATH")
    if env:
        return env
    pats = [
        "/opt/pw-browsers/chromium-*/chrome-linux*/chrome",
        "/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux*/chrome-headless-shell",
        os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome"),
    ]
    for pat in pats:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[-1]
    return None


def launch(p, **kw):
    """まず Playwright の既定の ブラウザを ためし、無ければ 見つけた 実行ファイルで 起動する。"""
    args = kw.pop("args", [])
    if os.environ.get("CHROME_PATH"):
        return p.chromium.launch(executable_path=os.environ["CHROME_PATH"], args=args, **kw)
    try:
        return p.chromium.launch(args=args, **kw)
    except Exception:
        exe = find_chrome()
        if not exe:
            raise
        return p.chromium.launch(executable_path=exe, args=args, **kw)


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        # テスト中に 古いキャッシュを 見ないように
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class _Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def _port_open(port):
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def ensure_server(port=None):
    """BASE の URL を かえす。BASE_URL 環境変数 > 8000番で動いているサーバ > 自前で立てる。"""
    if os.environ.get("BASE_URL"):
        return os.environ["BASE_URL"].rstrip("/")
    port = port or int(os.environ.get("PORT", "8000"))
    if _port_open(port):
        return f"http://127.0.0.1:{port}"
    handler = lambda *a, **k: _Quiet(*a, directory=str(ROOT), **k)  # noqa: E731
    srv = _Server(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}"


def route_images(ctx, mode="local"):
    """絵カード画像の 通信を さしかえる。
    mode="local": ローカルに あれば それを返し、無ければ 404(→絵文字フォールバック)
    mode="abort": ぜんぶ 落とす(CI など 画像が 無い 環境と 同じ)"""
    def handle(route):
        if mode == "local" and PD_IMAGES.is_dir():
            name = route.request.url.split("/PictureDictionary/images/", 1)[-1].split("?")[0]
            from urllib.parse import unquote
            f = PD_IMAGES / unquote(name)
            if f.is_file():
                return route.fulfill(status=200, body=f.read_bytes(),
                                     headers={"Content-Type": "image/jpeg",
                                              "Access-Control-Allow-Origin": "*"})
            return route.fulfill(status=404, body=b"")
        return route.abort()
    ctx.route("**/PictureDictionary/**", handle)
    # Google Fonts は 取れない 環境が あるので 落とす(待ち時間を なくす)
    ctx.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    ctx.route("**/fonts.gstatic.com/**", lambda r: r.abort())


def has_local_images():
    return PD_IMAGES.is_dir()
