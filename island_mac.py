"""Island on a Mac: what the Windows parts of the island do, done the Mac way. Only imported on macOS.

- the notch panel: the island's window above the menu bar, on every Space and over fullscreen apps, never taking
  the focus (like Boring Notch: NSPanel at the main-menu level + 3)
- the notch itself: how wide and tall the camera housing is, so the island leaves it a gap
- now playing from any player (Spotify, Music, browsers...) via mediaremote-adapter, which macOS 15.4+ requires
- play / pause / next / previous / seek through MediaRemote (sending commands needs no entitlement)
- the app in front, idle time, a fullscreen app on a screen, battery, volume, apps in /Applications + their icons

Everything degrades quietly: a missing piece means that feature is off, never a crash.
"""
import base64
import ctypes
import ctypes.util
import json
import os
import plistlib
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MAC = sys.platform == "darwin"

AppKit = Quartz = objc = None
if MAC:
    try:
        import objc                                          # noqa: F811
        import AppKit                                        # noqa: F811
        import Quartz                                        # noqa: F811
    except Exception as e:                                   # pyobjc missing: the island still runs, plainer
        print("mac: pyobjc unavailable:", e)


# ============================================================== the notch panel
LEVEL = 24 + 3          # NSMainMenuWindowLevel + 3, as Boring Notch
CB_ALL_SPACES, CB_STATIONARY, CB_IGNORES_CYCLE, CB_FS_AUX = 1 << 0, 1 << 4, 1 << 6, 1 << 8


def nswindow(widget):
    """The NSWindow behind a Qt top-level widget (winId() is its NSView on macOS)."""
    if objc is None:
        return None
    try:
        view = objc.objc_object(c_void_p=int(widget.winId()))
        return view.window()
    except Exception as e:
        print("mac: no NSWindow:", e)
        return None


def make_panel(widget, level=LEVEL, all_spaces=True):
    """Turn a Qt window into a notch panel: above the menu bar, on every Space and over fullscreen apps,
    no shadow, never steals the focus. Safe to call again (Qt can rebuild the native window)."""
    w = nswindow(widget)
    if w is None:
        return False
    try:
        w.setLevel_(level)
        cb = CB_STATIONARY | CB_IGNORES_CYCLE | CB_FS_AUX | (CB_ALL_SPACES if all_spaces else 0)
        w.setCollectionBehavior_(cb)
        w.setHasShadow_(False)
        w.setHidesOnDeactivate_(False)
        w.setCanHide_(False)                                 # Cmd+H / "hide others" never hide the notch
        w.setOpaque_(False)
        w.setBackgroundColor_(AppKit.NSColor.clearColor())
        if hasattr(w, "setBecomesKeyOnlyIfNeeded_"):
            w.setBecomesKeyOnlyIfNeeded_(True)
        if hasattr(w, "setAnimationBehavior_"):
            w.setAnimationBehavior_(2)                       # NSWindowAnimationBehaviorNone: no zoom-in on show
        place_frame(widget, w)
        hover_always(widget)
        if widget.isVisible():
            w.setAlphaValue_(max(0.0, min(1.0, float(widget.windowOpacity()))))
            w.orderFrontRegardless()                         # as Boring Notch: in front even while another app is active
        return True
    except Exception as e:
        print("mac: panel setup failed:", e)
        return False


TA_MOVED, TA_ACTIVE_IN_APP, TA_ALWAYS = 0x02, 0x40, 0x80


def hover_always(widget):
    """Qt only tracks the mouse while its app is the active one (NSTrackingActiveInActiveApp), and Island never is -
    so hovering the notch would do nothing. Add a twin of Qt's own tracking area that works always (as Boring Notch's
    SwiftUI hover does), with the same owner, so Qt - and the page - get the moves. Returns True if it is in place."""
    if objc is None or AppKit is None:
        return False
    try:
        view = objc.objc_object(c_void_p=int(widget.winId()))
        areas = list(view.trackingAreas() or [])
        if any(int(a.options()) & TA_ALWAYS for a in areas):     # Qt 6.12's own area already is (0x287): nothing to do
            return True
        qt = next((a for a in areas if int(a.options()) & TA_MOVED and a.owner() is not None), None)
        if qt is None:
            return False
        opts = (int(qt.options()) & ~TA_ACTIVE_IN_APP) | TA_ALWAYS
        view.addTrackingArea_(AppKit.NSTrackingArea.alloc().initWithRect_options_owner_userInfo_(
            view.bounds(), opts, qt.owner(), {"island": 1}))
        return True
    except Exception as e:
        print("mac: hover tracking:", e)
        return False


def _cocoa_rect(widget):
    """The widget's Qt geometry (top-left origin, y down) as a Cocoa frame (bottom-left origin of the main screen)."""
    g = widget.frameGeometry()
    top = AppKit.NSScreen.screens()[0].frame().size.height
    return AppKit.NSMakeRect(g.x(), top - (g.y() + g.height()), g.width(), g.height())


def place_frame(widget, w=None):
    """Put the native window exactly where Qt wants it - AppKit would push it below the menu bar otherwise."""
    w = w or nswindow(widget)
    if w is None:
        return
    try:
        r, f = _cocoa_rect(widget), w.frame()
        if (abs(f.origin.x - r.origin.x) > .5 or abs(f.origin.y - r.origin.y) > .5
                or abs(f.size.width - r.size.width) > .5 or abs(f.size.height - r.size.height) > .5):
            w.setFrame_display_(r, True)
    except Exception as e:
        print("mac: frame:", e)


def keep_panel(widget, level=LEVEL):
    """Every second: back above the menu bar, at the very top, on screen - if Qt or AppKit moved it."""
    w = nswindow(widget)
    if w is None:
        return
    try:
        if int(w.level()) != level:
            make_panel(widget, level)
            return
        place_frame(widget, w)
        hover_always(widget)                                  # Qt may rebuild its tracking areas
        if widget.isVisible() and not w.isVisible():
            w.orderFrontRegardless()
    except Exception:
        pass


def hide_dock_icon():
    """Island lives in the notch and the menu bar, not the Dock (like LSUIElement for a script run)."""
    if AppKit is None:
        return
    try:
        AppKit.NSApplication.sharedApplication().setActivationPolicy_(1)   # NSApplicationActivationPolicyAccessory
    except Exception as e:
        print("mac: activation policy:", e)


def step_back():
    """Opening the app (or logging in) makes it the active app; the island never needs focus to show, so hand it back
    to whatever was in front - like Boring Notch, which you never "switch to"."""
    if AppKit is None:
        return
    try:
        app = AppKit.NSApplication.sharedApplication()
        if app.isActive():
            wins = [w for w in app.windows() if w.isVisible()]
            if any(int(w.styleMask()) & 1 for w in wins):      # a titled window (Setup, a dialog) is open: leave it
                return
            for w in wins:                                     # the notch, desktop widgets, the player: never hidden
                w.setCanHide_(False)
            app.hide_(None)        # nothing of ours hides - this only gives the focus back to the app before
            print("mac: handed the focus back", "ok" if not app.isActive() else "(still active)")
    except Exception as e:
        print("mac: step back:", e)


# ============================================================== screens and the notch
def _ns_for(qscreen):
    """The NSScreen matching a Qt screen (same size and x; Cocoa's y runs bottom-up)."""
    if AppKit is None:
        return None
    try:
        g = qscreen.geometry()
        best = None
        for s in AppKit.NSScreen.screens():
            f = s.frame()
            if int(f.size.width) == g.width() and int(f.size.height) == g.height():
                if best is None or int(f.origin.x) == g.x():
                    best = s
        return best
    except Exception:
        return None


def notch(qscreen):
    """{"w", "h", "mb"} in points: the camera housing on a notched MacBook screen (None if there is none), plus the
    menu bar height. ISLAND_FAKE_NOTCH=WxH pretends there is one (testing on Macs without a notch)."""
    fake = os.environ.get("ISLAND_FAKE_NOTCH")
    if fake:
        try:
            w, h = (int(v) for v in fake.lower().split("x"))
            return dict(w=w, h=h, mb=h, fake=True)
        except ValueError:
            pass
    s = _ns_for(qscreen)
    if s is None:
        return None
    try:
        f, vf = s.frame(), s.visibleFrame()
        mb = int(round(f.origin.y + f.size.height - (vf.origin.y + vf.size.height)))
        top = s.safeAreaInsets().top if hasattr(s, "safeAreaInsets") else 0
        if top and top > 0:
            left = s.auxiliaryTopLeftArea().size.width
            right = s.auxiliaryTopRightArea().size.width
            return dict(w=int(round(f.size.width - left - right)), h=int(round(top)), mb=mb)
        return dict(w=0, h=0, mb=mb)
    except Exception as e:
        print("mac: notch:", e)
        return None


# ============================================================== now playing (mediaremote-adapter)
def _vendor():
    for base in (os.path.join(HERE, "mac", "vendor"), os.path.join(HERE, "vendor"),
                 os.path.join(os.path.dirname(HERE), "Resources", "vendor")):
        pl = os.path.join(base, "mediaremote-adapter.pl")
        fw = os.path.join(base, "MediaRemoteAdapter.framework")
        if os.path.exists(pl) and os.path.isdir(fw):
            return pl, fw
    return None, None


_MR = None


def _mediaremote():
    """MediaRemote, loaded once: sending commands (play/pause/next/seek) works without an entitlement."""
    global _MR
    if _MR is None:
        try:
            _MR = ctypes.cdll.LoadLibrary("/System/Library/PrivateFrameworks/MediaRemote.framework/MediaRemote")
            _MR.MRMediaRemoteSendCommand.argtypes = [ctypes.c_int, ctypes.c_void_p]
            _MR.MRMediaRemoteSendCommand.restype = ctypes.c_bool
            _MR.MRMediaRemoteSetElapsedTime.argtypes = [ctypes.c_double]
        except Exception as e:
            print("mac: MediaRemote unavailable:", e)
            _MR = False
    return _MR or None


APP_NAMES = {"com.spotify.client": "Spotify", "com.apple.Music": "Music", "com.apple.TV": "TV",
             "com.apple.Safari": "Browser", "com.google.Chrome": "Browser", "company.thebrowser.Browser": "Browser",
             "org.mozilla.firefox": "Browser", "com.microsoft.edgemac": "Browser", "com.brave.Browser": "Browser",
             "com.apple.podcasts": "Podcasts", "com.tidal.desktop": "TIDAL", "com.amazon.music": "Amazon Music",
             "com.vivaldi.Vivaldi": "Browser", "com.operasoftware.Opera": "Browser", "com.apple.QuickTimePlayerX": "QuickTime",
             "org.videolan.vlc": "VLC", "com.colliderli.iina": "IINA"}


class MediaWorker(threading.Thread):
    """The Mac stand-in for the Windows MediaWorker: same interface (emit(dict | None), command, seek, mode_cmd,
    idle, ok, wake), fed by `perl mediaremote-adapter.pl <framework> stream` (JSON lines, diffs merged here)."""

    def __init__(self, emit):
        super().__init__(daemon=True)
        self.emit = emit
        self.ok = False
        self.idle = False
        self.last = None
        self.state = {}
        self.at = 0.0                  # when elapsedTime was true (our clock)
        self.proc = None
        self.wake = threading.Event()
        self.lock = threading.Lock()
        self.lines, self.err = 0, []
        self.check = threading.Event()

    def run(self):
        pl, fw = _vendor()
        if not pl:
            print("media: mediaremote-adapter not bundled (mac/vendor) - now playing is off")
            return
        self.ok = True
        threading.Thread(target=self.ticker, daemon=True).start()
        threading.Thread(target=self.checker, daemon=True).start()
        fails = 0
        while True:
            try:
                self.proc = subprocess.Popen(["/usr/bin/perl", pl, fw, "stream", "--debounce=80"],
                                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
                # its log goes to stderr: read it all the time, or a full pipe would stall the stream itself
                threading.Thread(target=self._errs, args=(self.proc,), daemon=True).start()
                for line in self.proc.stdout:
                    self.lines += 1
                    try:
                        msg = json.loads(line)
                    except ValueError:
                        continue
                    self.take(msg)
                    fails = 0
                self.proc.wait()
                print("media: adapter stream ended", self.proc.returncode, " | ".join(self.err[-3:])[:300])
            except Exception as e:
                print("media: adapter failed:", e)
            fails += 1
            time.sleep(min(30, 2 * fails))

    def _errs(self, proc):
        for line in proc.stderr:
            self.err.append(line.strip()[:200])
            del self.err[:-20]

    def take(self, msg):
        p = (msg or {}).get("payload") or {}
        with self.lock:
            if not msg.get("diff"):
                self.state = dict(p)
            else:
                for k, v in p.items():
                    if v is None:
                        self.state.pop(k, None)
                    else:
                        self.state[k] = v
            if "elapsedTime" in p or "playbackRate" in p or "playing" in p:
                self.at = time.time()
                ts = self.state.get("timestamp")
                if ts and "elapsedTime" in p:      # elapsedTime is true AT timestamp: catch up to now
                    try:
                        import datetime as dt
                        t = dt.datetime.fromisoformat(str(ts).replace("Z", "+00:00")).timestamp()
                        if 0 <= time.time() - t < 600:
                            self.at = t
                    except Exception:
                        pass
        self.push()

    def snapshot(self):
        with self.lock:
            s = dict(self.state)
            at = self.at
        title = s.get("title")
        if not title:
            return None
        playing = bool(s.get("playing"))
        dur = float(s.get("duration") or 0)
        pos = float(s.get("elapsedTime") or 0)
        if playing:
            pos += (time.time() - at) * float(s.get("playbackRate") or 1.0)
        if dur:
            pos = max(0.0, min(pos, dur))
        art = None
        if s.get("artworkData"):
            mime = s.get("artworkMimeType") or "image/jpeg"
            art = f"data:{mime};base64,{s['artworkData'].strip()}"
        bid = s.get("parentApplicationBundleIdentifier") or s.get("bundleIdentifier") or ""
        app = APP_NAMES.get(bid) or (bid.split(".")[-1].capitalize() if bid else "Media")
        shuf = None if s.get("shuffleMode") is None else s.get("shuffleMode") != 1
        rep = {1: 0, 2: 1, 3: 2}.get(s.get("repeatMode")) if s.get("repeatMode") is not None else None
        return dict(title=title, artist=s.get("artist") or "", album=s.get("album") or "", app=app[:18],
                    playing=playing, pos=round(pos, 1), dur=round(dur, 1), art=art, seek=bool(dur),
                    shuf=shuf, rep=rep, srcs=None, aumid=bid[:200])

    def push(self):
        out = self.snapshot()
        if out != self.last:
            self.last = out
            self.emit(out)

    def ticker(self):
        """The adapter only speaks on changes: move the position along like the Windows poll does."""
        while True:
            self.wake.wait(5.0 if self.idle else 1.2)
            self.wake.clear()
            try:
                self.push()
            except Exception as e:
                print("media tick:", e)

    def _get(self, art):
        pl, fw = _vendor()
        r = subprocess.run(["/usr/bin/perl", pl, fw, "get"] + ([] if art else ["--no-artwork"]),
                           capture_output=True, text=True, timeout=8)
        out = r.stdout.strip()
        return json.loads(out) if out else None

    def checker(self):
        """Safety net: on some Macs the stream never hears a player start (it only prints the state it began with).
        Until the stream has shown it's alive, ask `get` now and then (no cover = cheap; the cover only for a new
        song). Once the stream speaks on its own, this sleeps."""
        time.sleep(4)
        while True:
            with self.lock:
                playing, title = bool(self.state.get("playing")), self.state.get("title")
            live = self.lines >= 2
            self.check.wait(45.0 if live else 15.0 if self.idle else 2.5 if playing else 4.0)
            self.check.clear()
            if self.lines >= 2 and live:
                continue
            try:
                j = self._get(False)
            except Exception as e:
                print("media check:", e)
                time.sleep(10)
                continue
            if not isinstance(j, dict) or not j.get("title"):
                if title:
                    self.take({"diff": False, "payload": {}})
                continue
            with self.lock:
                same = j.get("title") == self.state.get("title") and j.get("artist") == self.state.get("artist")
                art = {k: self.state[k] for k in ("artworkData", "artworkMimeType") if k in self.state} if same else {}
            if not same:
                try:
                    full = self._get(True)
                    if isinstance(full, dict) and full.get("title") == j.get("title"):
                        art = {k: full[k] for k in ("artworkData", "artworkMimeType") if k in full}
                except Exception:
                    pass
            self.take({"diff": False, "payload": {**j, **art}})

    # -- controls (same names as the Windows worker)
    CMD = {"toggle": 2, "play": 0, "pause": 1, "next": 4, "prev": 5}

    def command(self, what):
        mr = _mediaremote()
        if mr is not None and what in self.CMD:
            try:
                mr.MRMediaRemoteSendCommand(self.CMD[what], None)
            except Exception as e:
                print("media command:", e)
        else:
            self._adapter("send", str(self.CMD.get(what, 2)))
        threading.Timer(0.35, self.wake.set).start()
        threading.Timer(0.6, self.check.set).start()          # the safety net looks right away too

    def seek(self, secs):
        mr = _mediaremote()
        if mr is not None:
            try:
                mr.MRMediaRemoteSetElapsedTime(float(max(0.0, secs)))
            except Exception as e:
                print("media seek:", e)
        else:
            self._adapter("seek", str(int(max(0.0, secs) * 1_000_000)))
        with self.lock:
            self.state["elapsedTime"] = float(max(0.0, secs))
            self.at = time.time()
        threading.Timer(0.3, self.wake.set).start()

    def mode_cmd(self, what):
        with self.lock:
            s = dict(self.state)
        if what == "shuffle":
            self._adapter("shuffle", "1" if s.get("shuffleMode", 1) != 1 else "3")
        elif what == "repeat":
            nxt = {1: 3, 3: 2, 2: 1}.get(s.get("repeatMode") or 1, 1)    # off -> all -> one -> off
            self._adapter("repeat", str(nxt))
        threading.Timer(0.4, self.wake.set).start()

    def media_key(self, what):
        self.command(what)

    def _adapter(self, *args):
        pl, fw = _vendor()
        if not pl:
            return
        try:
            subprocess.Popen(["/usr/bin/perl", pl, fw, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            print("media adapter", args, e)


# ============================================================== apps, input, fullscreen, power
def frontmost():
    """(name, bundle id, pid) of the app in front, or ("", "", 0)."""
    if AppKit is None:
        return "", "", 0
    try:
        a = AppKit.NSWorkspace.sharedWorkspace().frontmostApplication()
        return str(a.localizedName() or ""), str(a.bundleIdentifier() or ""), int(a.processIdentifier())
    except Exception:
        return "", "", 0


def frontmost_exe():
    """The Windows code compares lower-case exe names ("spotify.exe"): the Mac app name in that shape."""
    n = frontmost()[0]
    return (n.lower().replace(" ", "") + ".exe") if n else ""


def activate(name):
    """Bring a running app to the front by name ("spotify.exe" or "Spotify"). True if it was running."""
    if AppKit is None:
        return False
    want = name.lower().replace(".exe", "").replace(" ", "")
    try:
        for a in AppKit.NSWorkspace.sharedWorkspace().runningApplications():
            n = str(a.localizedName() or "").lower().replace(" ", "")
            if n == want:
                a.activateWithOptions_(1 << 1)               # NSApplicationActivateIgnoringOtherApps
                return True
    except Exception as e:
        print("mac: activate:", e)
    return False


def idle_seconds():
    """Seconds since the last key / click / mouse move (no permission needed)."""
    if Quartz is None:
        return 0.0
    try:
        return float(Quartz.CGEventSourceSecondsSinceLastEventType(Quartz.kCGEventSourceStateCombinedSessionState,
                                                                  Quartz.kCGAnyInputEventType))
    except Exception:
        return 0.0


def fullscreen_on(qscreen, own_pids=()):
    """True while a fullscreen app covers that screen (a normal window exactly the screen's size, not ours)."""
    if Quartz is None:
        return False
    try:
        g = qscreen.geometry()
        wins = Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionOnScreenOnly | Quartz.kCGWindowListExcludeDesktopElements,
                                                 Quartz.kCGNullWindowID) or []
        me = {os.getpid(), *own_pids}
        for w in wins:
            if w.get("kCGWindowLayer", 1) != 0 or w.get("kCGWindowOwnerPID") in me:
                continue
            b = w.get("kCGWindowBounds") or {}
            if (int(b.get("X", -1)) == g.x() and int(b.get("Y", -1)) == g.y()
                    and int(b.get("Width", 0)) == g.width() and int(b.get("Height", 0)) == g.height()):
                if str(w.get("kCGWindowOwnerName") or "") not in ("Finder", "Dock", "Window Server"):
                    return True
    except Exception as e:
        print("mac: fullscreen check:", e)
    return False


def battery():
    """{"pct", "plugged", "secs"} or None (a desktop Mac)."""
    try:
        import psutil
        b = psutil.sensors_battery()
        if b is None:
            return None
        return dict(pct=round(b.percent), plugged=bool(b.power_plugged),
                    secs=None if b.secsleft in (psutil.POWER_TIME_UNLIMITED, psutil.POWER_TIME_UNKNOWN) else int(b.secsleft))
    except Exception:
        return None


def osa(script, timeout=4):
    try:
        r = subprocess.run(["/usr/bin/osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception:
        return ""


def volume():
    """Output volume 0-100 and muted, via AppleScript (fast enough for an occasional read)."""
    out = osa("set v to get volume settings\nreturn (output volume of v as text) & \",\" & (output muted of v as text)")
    try:
        v, m = out.split(",")
        return int(v), m.strip() == "true"
    except ValueError:
        return None, None


def set_volume(pct):
    osa(f"set volume output volume {int(max(0, min(100, pct)))}")


# ------------------------------------------------------------------ volume HUD (Core Audio, no subprocess)
def _cc(s):
    return int.from_bytes(s.encode(), "big")


class _Addr(ctypes.Structure):
    _fields_ = [("sel", ctypes.c_uint32), ("scope", ctypes.c_uint32), ("elem", ctypes.c_uint32)]


_CA = []


def _coreaudio():
    if not _CA:
        try:
            ca = ctypes.CDLL("/System/Library/Frameworks/CoreAudio.framework/CoreAudio")
            ca.AudioObjectGetPropertyData.restype = ctypes.c_int32
            ca.AudioObjectGetPropertyData.argtypes = [ctypes.c_uint32, ctypes.POINTER(_Addr), ctypes.c_uint32,
                                                      ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p]
            ca.AudioObjectHasProperty.restype = ctypes.c_bool
            ca.AudioObjectHasProperty.argtypes = [ctypes.c_uint32, ctypes.POINTER(_Addr)]
            _CA.append(ca)
        except OSError as e:
            print("mac: no Core Audio:", e)
            _CA.append(None)
    return _CA[0]


def _prop(ca, obj, sel, scope, elem, ctype):
    a = _Addr(_cc(sel), _cc(scope), elem)
    if not ca.AudioObjectHasProperty(obj, ctypes.byref(a)):
        return None
    out, n = ctype(), ctypes.c_uint32(ctypes.sizeof(ctype))
    if ca.AudioObjectGetPropertyData(obj, ctypes.byref(a), 0, None, ctypes.byref(n), ctypes.byref(out)) != 0:
        return None
    return out.value


def output_volume():
    """(volume 0..1, muted) of the current output device, or None (e.g. HDMI/AirPlay with no software volume)."""
    ca = _coreaudio()
    if not ca:
        return None
    dev = _prop(ca, 1, "dOut", "glob", 0, ctypes.c_uint32)          # the system object -> default output device
    if not dev:
        return None
    v = _prop(ca, dev, "vmvc", "outp", 0, ctypes.c_float)          # the "main" volume the menu-bar slider shows
    if v is None:
        ch = [x for x in (_prop(ca, dev, "volm", "outp", e, ctypes.c_float) for e in (0, 1, 2)) if x is not None]
        v = sum(ch) / len(ch) if ch else None
    if v is None:
        return None
    m = _prop(ca, dev, "mute", "outp", 0, ctypes.c_uint32)
    return round(float(v), 3), bool(m)


class VolumeWatch(threading.Thread):
    """Reads the output volume 4x a second (a plain Core Audio call, ~10 microseconds) and calls fn(v, muted)
    when it changes - so the volume keys, the menu-bar slider and AirPods all show in the island."""

    def __init__(self, fn):
        super().__init__(daemon=True, name="mac-volume")
        self.fn, self.stop = fn, False

    def run(self):
        last = output_volume()
        while not self.stop:
            time.sleep(0.25)
            cur = output_volume()
            if cur is not None and last is not None and cur != last:
                try:
                    self.fn(*cur)
                except Exception as e:
                    print("mac volume:", e)
            last = cur if cur is not None else last


def open_path(p):
    """Open a file, folder, app or link the Mac way."""
    try:
        subprocess.Popen(["/usr/bin/open", str(p)])
        return True
    except Exception as e:
        print("mac: open:", e)
        return False


def reveal(p):
    try:
        subprocess.Popen(["/usr/bin/open", "-R", str(p)])
    except Exception as e:
        print("mac: reveal:", e)


def chime(kind="info"):
    snd = {"water": "Tink", "nag": "Basso", "ai": "Glass", "done": "Hero", "timer": "Glass"}.get(kind, "Pop")
    path = f"/System/Library/Sounds/{snd}.aiff"
    if os.path.exists(path):
        try:
            subprocess.Popen(["/usr/bin/afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass


# ---- apps for the launcher ("+" picker): /Applications and friends, icons as PNG files
APP_DIRS = ["/Applications", "/Applications/Utilities", "/System/Applications", "/System/Applications/Utilities",
            os.path.expanduser("~/Applications")]


def list_apps():
    """[{"name", "path", "appid"}] of the installed apps, sorted by name."""
    seen, out = set(), []
    for d in APP_DIRS:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if not n.endswith(".app"):
                continue
            name = n[:-4]
            if name.lower() in seen:
                continue
            seen.add(name.lower())
            p = os.path.join(d, n)
            out.append(dict(name=name, path=p, appid="mac:" + p))
    return sorted(out, key=lambda a: a["name"].lower())


def app_icon_png(path, cache_dir, size=64):
    """The app's icon as a PNG file (cached), or None."""
    if AppKit is None:
        return None
    try:
        os.makedirs(cache_dir, exist_ok=True)
        key = "".join(ch if ch.isalnum() else "_" for ch in os.path.basename(path))[:80]
        out = os.path.join(cache_dir, f"{key}-{size}.png")
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(path):
            return out
        img = AppKit.NSWorkspace.sharedWorkspace().iconForFile_(path)
        img.setSize_(AppKit.NSMakeSize(size, size))
        rep = AppKit.NSBitmapImageRep.alloc().initWithData_(img.TIFFRepresentation())
        data = rep.representationUsingType_properties_(AppKit.NSBitmapImageFileTypePNG, None)
        data.writeToFile_atomically_(out, True)
        return out
    except Exception as e:
        print("mac: icon:", e)
        return None


def open_app(path_or_name):
    if os.path.exists(path_or_name):
        return open_path(path_or_name)
    try:
        subprocess.Popen(["/usr/bin/open", "-a", path_or_name])
        return True
    except Exception:
        return False


# ============================================================== a global hotkey (Carbon: no Accessibility needed)
class EventHotKeyID(ctypes.Structure):
    _fields_ = [("signature", ctypes.c_uint32), ("id", ctypes.c_uint32)]


class EventTypeSpec(ctypes.Structure):
    _fields_ = [("eventClass", ctypes.c_uint32), ("eventKind", ctypes.c_uint32)]


def _fourcc(s):
    return int.from_bytes(s.encode("ascii"), "big")


_HK = {"refs": [], "cb": None, "handlers": {}}
OPTION, CONTROL, COMMAND, SHIFT = 2048, 4096, 256, 512
KEY_SPACE = 49


def hotkey(keycode, mods, fn):
    """Call fn() (on the main thread) when the key combo is pressed anywhere. True if macOS accepted the combo."""
    try:
        carbon = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/Carbon.framework/Carbon")
    except OSError as e:
        print("mac: no Carbon for hotkeys:", e)
        return False
    if _HK["cb"] is None:
        HANDLER = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)

        def on_key(_call, event, _data):
            hk = EventHotKeyID()
            carbon.GetEventParameter(ctypes.c_void_p(event), _fourcc("----"), _fourcc("hkid"), None,
                                     ctypes.sizeof(hk), None, ctypes.byref(hk))
            f = _HK["handlers"].get(hk.id)
            if f:
                try:
                    f()
                except Exception as e:
                    print("hotkey:", e)
            return 0
        _HK["cb"] = HANDLER(on_key)
        carbon.GetApplicationEventTarget.restype = ctypes.c_void_p
        spec = EventTypeSpec(_fourcc("keyb"), 5)                    # kEventClassKeyboard / kEventHotKeyPressed
        ref = ctypes.c_void_p()
        carbon.InstallEventHandler(ctypes.c_void_p(carbon.GetApplicationEventTarget()), _HK["cb"], 1,
                                   ctypes.byref(spec), None, ctypes.byref(ref))
    hid = len(_HK["handlers"]) + 1
    out = ctypes.c_void_p()
    st = carbon.RegisterEventHotKey(ctypes.c_uint32(keycode), ctypes.c_uint32(mods),
                                    EventHotKeyID(_fourcc("isld"), hid),
                                    ctypes.c_void_p(carbon.GetApplicationEventTarget()), 0, ctypes.byref(out))
    if st != 0:
        print(f"mac: hotkey {keycode}/{mods} refused ({st})")
        return False
    _HK["handlers"][hid] = fn
    _HK["refs"].append(out)
    return True


# ============================================================== AirDrop + hiding from screen sharing
def airdrop(paths):
    """Open the AirDrop sheet for these files."""
    if AppKit is None:
        return False
    try:
        svc = AppKit.NSSharingService.sharingServiceNamed_(AppKit.NSSharingServiceNameSendViaAirDrop)
        items = [AppKit.NSURL.fileURLWithPath_(p) for p in paths if os.path.exists(p)]
        if svc is None or not items or not svc.canPerformWithItems_(items):
            return False
        svc.performWithItems_(items)
        return True
    except Exception as e:
        print("mac: airdrop:", e)
        return False


def hide_from_capture(widget, on):
    """Keep the island out of screenshots, recordings and screen sharing (Zoom, Meet...) - or put it back."""
    w = nswindow(widget)
    if w is not None:
        try:
            w.setSharingType_(0 if on else 1)        # NSWindowSharingNone / ReadOnly
        except Exception as e:
            print("mac: sharing type:", e)


# ============================================================== start at login (a LaunchAgent)
AGENT = os.path.expanduser("~/Library/LaunchAgents/com.island.notch.plist")


def install_login(app_path):
    os.makedirs(os.path.dirname(AGENT), exist_ok=True)
    with open(AGENT, "wb") as f:
        plistlib.dump(dict(Label="com.island.notch", ProgramArguments=["/usr/bin/open", "-g", app_path],
                           RunAtLoad=True), f)
    return AGENT


def remove_login():
    try:
        os.remove(AGENT)
    except OSError:
        pass


def data_url(path):
    try:
        with open(path, "rb") as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode()
    except OSError:
        return None
