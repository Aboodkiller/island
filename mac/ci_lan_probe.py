"""Which part asks macOS for "find devices on your local network"? A bare Qt WebEngine view, nothing of Island's.
Usage: python mac/ci_lan_probe.py <out dir>  -> lan-probe.png (the whole screen after 8 s)."""
import os
import subprocess
import sys

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication

out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "out")
os.makedirs(out, exist_ok=True)
app = QApplication(sys.argv)
v = QWebEngineView()
v.resize(400, 300)
v.load(QUrl("about:blank"))
v.show()
QTimer.singleShot(8000, lambda: (subprocess.run(["/usr/sbin/screencapture", "-x", os.path.join(out, "00-lan-probe.png")]), app.quit()))
app.exec()
