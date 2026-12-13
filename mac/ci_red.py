"""Control tests at the notch level, top of the screen: (1) a plain red Qt panel, (2) a translucent Qt WebEngine panel
showing a red box - does each show above the menu bar on this Mac? -> 00-red.png (whole screen top after 4 s)."""
import os
import subprocess
import sys

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QColor
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import island_mac as M      # noqa: E402

out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "out")
os.makedirs(out, exist_ok=True)
app = QApplication(sys.argv)
FLAGS = Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.NoDropShadowWindowHint
a = QWidget()
a.setWindowFlags(FLAGS)
a.setStyleSheet("background:#e11d48")
a.setGeometry(100, 0, 250, 40)
a.show()
b = QWidget()
b.setWindowFlags(FLAGS)
b.setAttribute(Qt.WA_TranslucentBackground)
lay = QVBoxLayout(b)
lay.setContentsMargins(0, 0, 0, 0)
v = QWebEngineView(b)
v.page().setBackgroundColor(QColor(0, 0, 0, 0))
v.setHtml("<body style='margin:0;background:transparent'><div style='margin:0 0 0 20px;width:200px;height:40px;"
          "border-radius:0 0 16px 16px;background:#22c55e'></div></body>")
lay.addWidget(v)
b.setGeometry(500, 0, 300, 60)
b.show()


def go():
    M.make_panel(a)
    M.make_panel(b)


QTimer.singleShot(1500, go)
QTimer.singleShot(4500, lambda: (subprocess.run(["/usr/sbin/screencapture", "-x", "-R0,0,1024,120", os.path.join(out, "00-red.png")]), app.quit()))
app.exec()
