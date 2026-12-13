"""Runs Island on a real Mac (GitHub's macOS runner) and saves what it looks like, state by state, plus a report:
the panel's window level, the notch it found, now playing, memory. Usage: python mac/ci_shots.py <out dir>
ISLAND_FAKE_NOTCH=185x32 pretends the screen has a MacBook notch (the runners have none)."""
import base64
import json
import os
import subprocess
import sys

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "out")
os.makedirs(OUT, exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)


class Tee:
    def __init__(self, *s):
        self.s = s

    def write(self, x):
        for s in self.s:
            try:
                s.write(x)
                s.flush()
            except Exception:
                pass

    def flush(self):
        pass


LOG = open(os.path.join(OUT, "run.log"), "w", encoding="utf-8")
sys.stdout = sys.stderr = Tee(sys.__stdout__, LOG)
REPORT = {}
for name, val in (("island_settings.json", {"welcomed": True}), ("island_state.json", {"setup_seen": True})):
    if not os.path.exists(os.path.join(ROOT, name)):                    # skip the first-run Setup window
        with open(os.path.join(ROOT, name), "w") as f:
            json.dump(val, f)

import island2 as I                     # noqa: E402
import island_mac as M                  # noqa: E402
from PySide6.QtCore import QTimer, Qt   # noqa: E402
from PySide6.QtWidgets import QApplication   # noqa: E402

QApplication.setAttribute(Qt.AA_ShareOpenGLContexts)
app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)
M.hide_dock_icon()
host = I.Host()
host.show()

ART = "data:image/svg+xml;base64," + base64.b64encode(
    b'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
    b'<stop offset="0" stop-color="#ff6b9a"/><stop offset=".5" stop-color="#7c3aed"/><stop offset="1" stop-color="#0ea5e9"/>'
    b'</linearGradient></defs><rect width="64" height="64" fill="url(#g)"/><circle cx="40" cy="22" r="10" fill="#fde68a" opacity=".85"/></svg>').decode()
N = [0]


def shot(name, screen=True):
    def f():
        N[0] += 1
        base = os.path.join(OUT, f"{N[0]:02d}-{name}")
        host.view.grab().save(base + ".png")
        if screen:
            g = host.screen().geometry()
            subprocess.run(["/usr/sbin/screencapture", "-x", f"-R0,0,{g.width()},260", base + "-screen.png"], timeout=20)
        print("shot", name, flush=True)
    return f


def js(code):
    return lambda: host.page.runJavaScript(code)


def media():
    host.push_media(dict(title="other side of the ocean", artist="Malcolm Todd", album="Sweet Boy", app="Spotify",
                         playing=True, pos=41.0, dur=200.0, art=ART, seek=True, shuf=None, rep=None, srcs=None,
                         aumid="com.spotify.client"))


def level(tag):
    w = M.nswindow(host)
    try:
        REPORT.setdefault("levels", {})[tag] = int(w.level())
    except Exception as e:
        REPORT.setdefault("levels", {})[tag] = str(e)


def diag(tag):
    """What macOS thinks of the island's window: visible, alpha, occlusion, and the window server's own list."""
    w = M.nswindow(host)
    d = {}
    try:
        d.update(ns_visible=bool(w.isVisible()), alpha=float(w.alphaValue()), occl=int(w.occlusionState()),
                 hides_on_deactivate=bool(w.hidesOnDeactivate()), level=int(w.level()), num=int(w.windowNumber()),
                 opaque=bool(w.isOpaque()), on_active_space=bool(w.isOnActiveSpace()))
    except Exception as e:
        d["ns_error"] = str(e)
    d.update(qt_visible=host.isVisible(), exposed=bool(host.windowHandle() and host.windowHandle().isExposed()),
             geom=str(host.geometry()))
    try:
        wins = M.Quartz.CGWindowListCopyWindowInfo(M.Quartz.kCGWindowListOptionAll, M.Quartz.kCGNullWindowID) or []
        d["server"] = [dict(num=x.get("kCGWindowNumber"), layer=x.get("kCGWindowLayer"), alpha=x.get("kCGWindowAlpha"),
                            onscreen=x.get("kCGWindowIsOnscreen"), b=dict(x.get("kCGWindowBounds") or {}),
                            name=x.get("kCGWindowName"))
                       for x in wins if x.get("kCGWindowOwnerPID") == os.getpid()]
    except Exception as e:
        d["server_error"] = str(e)
    REPORT.setdefault("diag", {})[tag] = d
    try:
        subprocess.run(["/usr/sbin/screencapture", "-x", "-o", f"-l{d.get('num')}", os.path.join(OUT, f"win-{tag}.png")], timeout=20)
    except Exception as e:
        print("window capture:", e)
    print("diag", tag, json.dumps(d, default=str)[:1500], flush=True)


def report():
    w = M.nswindow(host)
    try:
        REPORT["window"] = dict(level=int(w.level()), behavior=int(w.collectionBehavior()), shadow=bool(w.hasShadow()),
                                frame=str(w.frame()), qt_geom=str(host.geometry()))
    except Exception as e:
        REPORT["window"] = f"error {e}"
    REPORT["notch"] = M.notch(host.screen())
    REPORT["screen"] = dict(geom=str(host.screen().geometry()), avail=str(host.screen().availableGeometry()),
                            dpr=host.screen().devicePixelRatio())
    REPORT["front"] = M.frontmost()
    REPORT["idle"] = M.idle_seconds()
    REPORT["battery"] = M.battery()
    REPORT["apps"] = len(M.list_apps())
    pl, fw = M._vendor()
    REPORT["adapter"] = bool(pl)
    if pl:
        r = subprocess.run(["/usr/bin/perl", pl, fw, "get"], capture_output=True, text=True, timeout=20)
        REPORT["adapter_get"] = dict(code=r.returncode, out=r.stdout[:300], err=r.stderr[:300])
    REPORT["media_worker_ok"] = bool(getattr(host.media, "ok", False))
    print("report", json.dumps(REPORT, default=str, indent=1), flush=True)


def ram():
    try:
        import psutil
        me = psutil.Process()
        procs = [me] + me.children(recursive=True)
        mb = {p.name(): round(p.memory_info().rss / 2**20) for p in procs}
        REPORT["ram_mb"] = dict(total=sum(mb.values()), procs=mb)
        print("ram", REPORT["ram_mb"], flush=True)
    except Exception as e:
        print("ram:", e)


def done():
    ram()
    with open(os.path.join(OUT, "report.json"), "w") as f:
        json.dump(REPORT, f, default=str, indent=1)
    app.quit()


T0 = __import__("time").time()


def start():
    """Shots begin once the page is really there (a cold runner needs ~8 s)."""
    if not host.ready and __import__("time").time() - T0 < 40:
        QTimer.singleShot(300, start)
        return
    REPORT["ready_s"] = round(__import__("time").time() - T0, 1)
    for ms, fn in seq:
        QTimer.singleShot(ms, fn)


T = 1500
seq = [
    (T, report), (T + 50, lambda: level("ready")), (T + 100, lambda: diag("ready")), (T + 200, shot("compact")),
    (T + 600, media), (T + 2600, shot("compact-music")),
    (T + 3000, js("S.compact=false; S.pillH=null; send('compact', false); renderPill(); setMode('pill')")), (T + 5200, shot("full-pill")), (T + 5300, lambda: diag("full")),
    (T + 5600, lambda: host.handle_cmd("focus 25")), (T + 6000, js("S.hud=null; setMode('pill')")), (T + 8200, shot("focus")),
    (T + 8600, js("S.compact=true; S.pillH=null; renderPill(); setMode('pill')")), (T + 10600, shot("compact-focus")),
    (T + 11000, lambda: host.handle_cmd("focus stop")), (T + 11200, js("S.hud=null; setMode('peek'); renderPeek()")), (T + 13400, shot("drawer")),
    (T + 13800, js("setMode('panel')")), (T + 16000, shot("panel")),
    (T + 16400, js("setMode('pill')")), (T + 18000, lambda: level("end")), (T + 18500, ram), (T + 19000, done),
]
QTimer.singleShot(500, start)
QTimer.singleShot(90_000, app.quit)        # never hang the runner
app.exec()
