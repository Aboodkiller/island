"""Control test: a plain red frameless Qt panel at the notch level. Does a simple window show above the menu bar
on this Mac? Usage: python mac/ci_red.py <out dir>  -> 00-red.png (whole screen after 3 s)."""
import os
import subprocess
import sys

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QWidget

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import island_mac as M      # noqa: E402

out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "out")
os.makedirs(out, exist_ok=True)
app = QApplication(sys.argv)
w = QWidget()
w.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.NoDropShadowWindowHint)
w.setStyleSheet("background:#e11d48")
w.setGeometry(300, 0, 400, 60)
w.show()
M.make_panel(w)
QTimer.singleShot(3000, lambda: (subprocess.run(["/usr/sbin/screencapture", "-x", "-R0,0,1024,200", os.path.join(out, "00-red.png")]), app.quit()))
app.exec()
