"""island_dash.py - the dashboard in its own process (r70).

Started by island2.py (DashProc):  pythonw island_dash.py <url> <screen x> <screen y> <zoom> <gpu index> [<island pid>]
It loads the deck page from the island's own server (the same page the phone uses, in its PC layout) and fills the
screen whose top-left corner is <screen x>,<screen y>. Being its own process it draws on the GPU that drives its own
screen (QT_D3D_ADAPTER_INDEX = <gpu index>, -1 = Windows' choice): with Armoury Crate "Ultimate" the laptop panel is on
the NVIDIA and the monitor on the Intel, and one process drawing windows on both had every frame of one of them copied
across: the island blinked while the dashboard ran.

island2.py <- stdout lines: "hwnd N", "zoom Z", "loaded ok|failed", "js <console error>", "log <text>"
island2.py -> stdin lines:  "front", "reload", "quit". stdin closing or the island's process ending = quit too.
"""
import os
import sys
import threading

OUT_LOCK = threading.Lock()


def out(line):
    try:
        with OUT_LOCK:
            sys.stdout.write(line.replace("\n", " ") + "\n")
            sys.stdout.flush()
    except Exception:
        pass


def main():
    if len(sys.argv) < 6:
        out("log usage: island_dash.py <url> <x> <y> <zoom> <gpu>")
        return 2
    url, sx, sy, zoom, gpu = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    if gpu >= 0:
        os.environ["QT_D3D_ADAPTER_INDEX"] = str(gpu)
    # r71: present the old way (copy, not flip). In Ultimate the NVIDIA drives the laptop panel, and a flip-model window there
    # is put on a hardware overlay plane (MPO), which the driver gets wrong: black bands rolling over the dashboard like a
    # wave. A copy-model window never goes on an overlay plane. ISLAND_DASH_FLIP=1 brings the flip model back.
    if os.environ.get("ISLAND_DASH_FLIP") != "1":
        os.environ["QT_D3D_NO_FLIP"] = "1"
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-logging --disable-renderer-accessibility")

    from PySide6.QtCore import Qt, QTimer, QUrl, QObject, Signal
    from PySide6.QtGui import QColor, QGuiApplication
    from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEnginePage

    WIN = sys.platform == "win32"
    if WIN:
        import ctypes
        user32 = ctypes.windll.user32

    class Page(QWebEnginePage):
        def javaScriptConsoleMessage(self, level, msg, line, src):
            if level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel and "qwebchannel.js" not in msg:
                out(f"js {msg[:300]} (line {line})")      # (qwebchannel.js: the island's own bridge, not used here)

    class Cmd(QObject):
        got = Signal(str)

    QApplication.setAttribute(Qt.AA_ShareOpenGLContexts)
    app = QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(True)

    def target_screen():
        for s in QGuiApplication.screens():
            g = s.geometry()
            if g.left() == sx and g.top() == sy:
                return s
        for s in QGuiApplication.screens():
            if s.geometry().contains(sx + 1, sy + 1):
                return s
        return QGuiApplication.primaryScreen()

    w = QWidget(None)
    w.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
    w.setWindowTitle("Island dashboard")
    w.setStyleSheet("background:#07080b")
    lay = QVBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    view = QWebEngineView(w)
    page = Page(view)
    view.setPage(page)
    page.setBackgroundColor(QColor("#07080b"))
    st = page.settings()
    st.setAttribute(QWebEngineSettings.ShowScrollBars, False)
    view.setContextMenuPolicy(Qt.NoContextMenu)
    lay.addWidget(view)
    state = {"zoom": zoom}

    def loaded(ok):
        if abs(view.zoomFactor() - state["zoom"]) >= .01:
            view.setZoomFactor(state["zoom"])            # a reload can reset it
        out(f"loaded {'ok' if ok else 'failed'}")
        if not ok:
            QTimer.singleShot(3000, view.reload)          # the island's server not up yet: try again

    page.loadFinished.connect(loaded)
    view.setZoomFactor(zoom)
    view.load(QUrl(url))

    def zoom_watch():
        z = round(view.zoomFactor(), 2)
        if abs(z - state["zoom"]) >= .01:
            state["zoom"] = z
            out(f"zoom {z}")

    zt = QTimer(w)
    zt.timeout.connect(zoom_watch)
    zt.start(1500)

    def front():
        w.raise_()
        w.activateWindow()
        if WIN:
            try:
                h = ctypes.c_void_p(int(w.winId()))
                f = 0x0001 | 0x0002 | 0x0040                     # NOSIZE | NOMOVE | SHOWWINDOW
                user32.SetWindowPos(h, ctypes.c_void_p(-1), 0, 0, 0, 0, f)   # topmost for a moment...
                user32.SetWindowPos(h, ctypes.c_void_p(-2), 0, 0, 0, 0, f)   # ...then normal again, but in front
                user32.SetForegroundWindow(h)
            except Exception as e:
                out(f"log front: {e}")

    def fit():
        s = target_screen()
        if w.windowHandle() is not None:
            w.windowHandle().setScreen(s)
        w.setGeometry(s.availableGeometry())
        front()

    out("log present: " + ("flip model" if os.environ.get("QT_D3D_NO_FLIP") != "1" else "copy model (no overlay planes)"))
    w.create()                                # put the window on that screen first (its own scaling), then size it
    fit()
    w.show()
    out(f"hwnd {int(w.winId())}")
    QTimer.singleShot(450, fit)               # once Windows has applied that screen's scaling: fill it again
    QTimer.singleShot(2500, lambda: out(f"log window {w.geometry().getRect()} on {w.screen().name()} visible={w.isVisible()}"))

    cmd = Cmd()

    def on_cmd(c):
        c = c.strip()
        if c == "quit":
            app.quit()
        elif c == "front":
            fit()
        elif c == "reload":
            view.reload()

    cmd.got.connect(on_cmd)

    def reader():
        try:
            for line in sys.stdin:
                cmd.got.emit(line)
        except Exception:
            pass
        cmd.got.emit("quit")                  # the island closed the pipe (quit or crashed): go too

    if sys.stdin is not None:
        threading.Thread(target=reader, daemon=True).start()
    ppid = int(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6].isdigit() else 0
    if WIN and ppid:                          # belt and braces: the island's process is gone -> go too
        ph = ctypes.windll.kernel32.OpenProcess(0x00100000, False, ppid)       # SYNCHRONIZE

        def parent_check():
            if ph and ctypes.windll.kernel32.WaitForSingleObject(ph, 0) == 0:  # signalled = it ended
                app.quit()

        pt = QTimer(w)
        pt.timeout.connect(parent_check)
        pt.start(2000)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main() or 0)
