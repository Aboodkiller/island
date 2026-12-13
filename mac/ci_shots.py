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

os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-features=MediaRouter,DialMediaRouteProvider,"
                      "CastMediaRouteProvider --disable-background-networking")      # what island2.main() sets on a Mac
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


DOM = ("JSON.stringify({mode:S.mode, cls:isl.className, morphing:MO.on, x:MO.x.map(Math.round), t:MO.t.map(Math.round),"
       " on:[...document.querySelectorAll('.layer.on')].map(e=>{const c=getComputedStyle(e), r=e.getBoundingClientRect();"
       " return e.id+' op='+c.opacity+' f='+c.filter+' vis='+c.visibility+' r='+[r.x,r.y,r.width,r.height].map(Math.round)}),"
       " pill:($('L-pill')||{}).innerText, pillLen:(($('L-pill')||{}).innerHTML||'').length, fps:window.__fps||null,"
       " vis:document.visibilityState, hidden:document.hidden,"
       " media:S.media?{t:S.media.title,a:S.media.artist,app:S.media.app,p:S.media.playing,pos:S.media.pos}:null,"
       " mm:window.__mm||0, md:window.__md||0})")


def settle(name, then, t0=None):
    """Wait for the island's shape spring to come to rest (a cold runner draws ~3 frames a second), then go on."""
    t0 = t0 or __import__("time").time()

    def got(r):
        busy = r is True and __import__("time").time() - t0 < 15
        if busy:
            QTimer.singleShot(250, lambda: settle(name, then, t0))
        else:
            REPORT.setdefault("settle_s", {})[name] = round(__import__("time").time() - t0, 1)
            then()
    host.page.runJavaScript("MO.on", 0, got)


def shot(name, screen=True, wait=True):
    def f(nxt):
        if wait:
            settle(name, lambda: _shot(name, screen, nxt))
        else:
            _shot(name, screen, nxt)
    f.chain = True
    return f


def _shot(name, screen, nxt):
    def dumped(r):
        REPORT.setdefault("dom", {})[name] = r
        print("dom", name, r, flush=True)
        _grab(name, screen)
        nxt()
    host.page.runJavaScript(DOM, 0, dumped)


def _grab(name, screen=True):
    if True:
        N[0] += 1
        base = os.path.join(OUT, f"{N[0]:02d}-{name}")
        host.view.grab().save(base + ".png")
        if screen:
            g = host.screen().geometry()
            subprocess.run(["/usr/sbin/screencapture", "-x", f"-R0,0,{g.width()},260", base + "-screen.png"], timeout=20)
        print("shot", name, flush=True)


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


def adapter_now(tag):
    pl, fw = M._vendor()
    if not pl:
        return
    try:
        r = subprocess.run(["/usr/bin/perl", pl, fw, "get"], capture_output=True, text=True, timeout=20)
        out = r.stdout.strip()
        try:
            j = json.loads(out)
            out = {k: j.get(k) for k in ("title", "artist", "bundleIdentifier", "playing", "playbackRate", "duration")} if j else j
        except ValueError:
            out = out[:300]
        REPORT.setdefault("adapter_now", {})[tag] = out
        print("adapter", tag, out, flush=True)
    except Exception as e:
        print("adapter", tag, e)
    subprocess.run(["/usr/sbin/screencapture", "-x", os.path.join(OUT, f"full-{tag}.png")], timeout=20)


def mouse(*pts, click=False):
    """Real mouse events through the window server (what a trackpad does), to test hover and click."""
    def f():
        Q = M.Quartz
        try:
            REPORT.setdefault("app_active", []).append(bool(M.AppKit.NSApplication.sharedApplication().isActive()))
            for x, y in pts:
                Q.CGEventPost(Q.kCGHIDEventTap, Q.CGEventCreateMouseEvent(None, Q.kCGEventMouseMoved, (x, y), 0))
                __import__("time").sleep(0.03)
            if click:
                x, y = pts[-1]
                for t in (Q.kCGEventLeftMouseDown, Q.kCGEventLeftMouseUp):
                    Q.CGEventPost(Q.kCGHIDEventTap, Q.CGEventCreateMouseEvent(None, t, (x, y), 0))
                    __import__("time").sleep(0.06)
        except Exception as e:
            print("mouse:", e)
    return f


def worker_state(tag):
    w = host.media
    d = dict(lines=getattr(w, "lines", None), err=getattr(w, "err", None), state_title=(getattr(w, "state", {}) or {}).get("title"),
             last=(getattr(w, "last", None) or {}).get("title") if getattr(w, "last", None) else None,
             proc=(w.proc.poll() if getattr(w, "proc", None) else "none"))
    REPORT.setdefault("worker", {})[tag] = d
    print("worker", tag, d, flush=True)
    pl, fw = M._vendor()
    if pl and tag == "playing":                         # the stream itself, 4 s, while the player plays
        try:
            r = subprocess.run(["/usr/bin/perl", pl, fw, "stream", "--no-artwork"], capture_output=True, text=True, timeout=4)
        except subprocess.TimeoutExpired as e:
            r = e
        out = (r.stdout or b"")
        err = (r.stderr or b"")
        out = out.decode() if isinstance(out, bytes) else out
        err = err.decode() if isinstance(err, bytes) else err
        REPORT["stream_probe"] = dict(out=out[:1500], err=err[:800])
        print("stream probe", REPORT["stream_probe"], flush=True)


def tracking():
    try:
        v = M.objc.objc_object(c_void_p=int(host.winId()))
        REPORT["tracking"] = [dict(opts=hex(int(a.options())), ours=bool(a.userInfo() and a.userInfo().get("island")))
                              for a in v.trackingAreas()]
        print("tracking", REPORT["tracking"], flush=True)
    except Exception as e:
        print("tracking:", e)


PLAYER = []


STREAMS = {}


def streams_start():
    """Three adapter streams started BEFORE the player: which of them hear it start?"""
    pl, fw = M._vendor()
    if not pl:
        return
    for k, extra in (("plain", []), ("debounce", ["--debounce=80"]), ("nodiff", ["--no-diff", "--no-artwork"])):
        STREAMS[k] = subprocess.Popen(["/usr/bin/perl", pl, fw, "stream"] + extra, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, text=True)


def streams_stop():
    for k, p in STREAMS.items():
        p.terminate()
        try:
            out, err = p.communicate(timeout=5)
        except Exception as e:
            out, err = "", str(e)
        REPORT.setdefault("streams", {})[k] = dict(lines=len(out.splitlines()), out=out[-1200:], err=err[-400:])
        print("stream", k, REPORT["streams"][k]["lines"], out[-300:].replace("\n", " | "), flush=True)


def real_player():
    """A real now-playing app (mac/ci_player.py: AVPlayer + MPNowPlayingInfoCenter, like Spotify) playing a clip."""
    clip = os.path.join(OUT, "island-test.aiff")
    try:
        subprocess.run(["/usr/bin/say", "-o", clip, "This is the island now playing test. " * 8], timeout=60)
        log = open(os.path.join(OUT, "player.log"), "w")
        PLAYER.append(subprocess.Popen([sys.executable, os.path.join(ROOT, "mac", "ci_player.py"), clip, "90"],
                                       stdout=log, stderr=log))
    except Exception as e:
        print("player:", e)


def stop_player():
    for p in PLAYER:
        p.terminate()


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
    REPORT["volume"] = M.output_volume()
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
    try:                                    # the runner's cursor may sit over the island and hover it open
        M.Quartz.CGWarpMouseCursorPosition((host.screen().geometry().width() - 40, host.screen().geometry().height() - 40))
    except Exception as e:
        print("cursor:", e)
    host.page.runJavaScript("addEventListener('mousemove',()=>window.__mm=(window.__mm||0)+1,true);"
                            "addEventListener('mousedown',()=>window.__md=(window.__md||0)+1,true)")
    host.page.runJavaScript("(()=>{let n=0,t0=performance.now();const f=t=>{n++;if(t-t0<2000)requestAnimationFrame(f);"
                            "else window.__fps=+(n*1000/(t-t0)).toFixed(1)};requestAnimationFrame(f)})()")
    run(0)


def run(i):
    """The steps run one after another; a shot waits for the island to settle, so a slow runner never shoots mid-morph."""
    if i >= len(seq):
        return
    wait, fn = seq[i]

    def go():
        if getattr(fn, "chain", False):
            fn(lambda: run(i + 1))
        else:
            fn()
            run(i + 1)
    QTimer.singleShot(wait, go)


seq = [            # (ms after the previous step, step)
    (1500, report), (50, lambda: level("ready")), (50, lambda: diag("ready")), (100, shot("compact")),
    (300, media), (2000, shot("compact-music")),
    (300, js("S.compact=false; S.pillH=null; send('compact', false); renderPill(); setMode('pill')")), (2000, shot("full-pill")),
    (100, lambda: diag("full")),
    (300, lambda: host.handle_cmd("focus 25")), (400, js("S.hud=null; setMode('pill')")), (2000, shot("focus")),
    (300, js("S.compact=true; S.pillH=null; renderPill(); setMode('pill')")), (2000, shot("compact-focus")),
    (300, lambda: host.handle_cmd("focus stop")), (200, js("S.hud=null; renderPill(); setMode('pill')")), (2000, shot("compact-after")),
    (300, js("S.hud=null; setMode('peek'); renderPeek()")), (2000, shot("drawer")),
    (300, js("setMode('panel')")), (2000, shot("panel")),
    (300, lambda: host.js("toast", dict(cat="WA", kicker="Water", title="Drink a glass now", body="0.5 / 3 L today", body2="",
                                         actions=["Done"], timeout=20, more=0))), (1500, shot("toast")),
    (300, js("setMode('pill')")), (1500, lambda: M.set_volume(30)), (900, shot("vol-hud", wait=False)),
    (1500, lambda: REPORT.__setitem__("volume_after", M.output_volume())),
    (300, streams_start), (1500, real_player), (5000, lambda: adapter_now("playing")), (100, lambda: worker_state("playing")), (500, shot("now-playing")),
    (300, js("setMode('peek'); renderPeek()")), (2500, shot("now-playing-drawer")), (300, js("setMode('pill')")),
    (500, lambda: host.media.command("pause")), (2500, lambda: adapter_now("paused")), (100, lambda: worker_state("paused")), (300, shot("paused")),
    (300, lambda: host.media.command("play")), (2500, lambda: adapter_now("resumed")), (300, shot("resumed")),
    (300, streams_stop), (300, stop_player),
    (300, tracking), (300, js("S.compact=true; S.pillH=null; renderPill(); setMode('pill')")),
    (1500, mouse((512, 400), (512, 250), (512, 120), (512, 60), (512, 30), (500, 16), (512, 14))), (1800, shot("hover")),
    (300, mouse((512, 300), (700, 500), (900, 650))), (2500, shot("unhover")),
    (300, mouse((512, 200), (512, 60), (512, 14))), (1500, mouse((512, 16), click=True)), (2500, shot("clicked")),
    (300, mouse((900, 650))), (300, js("setMode('pill')")),
    (300, lambda: level("end")), (300, ram), (300, done),
]
QTimer.singleShot(500, start)
QTimer.singleShot(180_000, app.quit)        # never hang the runner
app.exec()
