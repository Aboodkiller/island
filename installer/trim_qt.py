"""Shrinks the installer's private Python: drops every part of Qt the island never loads.

Run by build.ps1 with the bundled Python, after `pip install` and before check_qt.py:
    python trim_qt.py <python dir>
Keeps the Qt modules the island imports, everything they load (worked out from the DLL import tables), Qt WebEngine's
runtime files and the English/Arabic locales. Removes 3D, charts, QML, multimedia (ffmpeg), designer tools, debug
resource packs, Qt's translations and tkinter. Needs `pefile` (build.ps1 installs it for this step and removes it).
"""
import os
import shutil
import sys

import pefile

USED = ["QtCore", "QtGui", "QtNetwork", "QtWebChannel", "QtWebEngineCore", "QtWebEngineWidgets", "QtWidgets"]
PLUGIN_DIRS = {"platforms", "styles", "imageformats", "iconengines", "tls", "networkinformation", "generic",
               "platforminputcontexts"}
LOCALES = {"en-US.pak", "en-GB.pak", "ar.pak"}
DROP_DIRS = ["qml", "metatypes", "typesystems", "include", "glue", "doc", "examples", "scripts"]


def imports(path):
    try:
        pe = pefile.PE(path, fast_load=True)
        pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"],
                                               pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT"]])
    except Exception:
        return []
    out = []
    for attr in ("DIRECTORY_ENTRY_IMPORT", "DIRECTORY_ENTRY_DELAY_IMPORT"):
        out += [e.dll.decode(errors="ignore").lower() for e in getattr(pe, attr, [])]
    pe.close()
    return out


def size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs)


def main(pydir):
    sp = os.path.join(pydir, "Lib", "site-packages")
    ps6 = os.path.join(sp, "PySide6")
    if not os.path.isdir(ps6):
        sys.exit(f"no PySide6 in {sp}")
    files = {}
    for d, _, fs in os.walk(sp):
        for f in fs:
            if f.lower().endswith((".dll", ".pyd", ".exe")):
                files.setdefault(f.lower(), os.path.join(d, f))
    plugdir = os.path.join(ps6, "plugins")
    seeds = [m.lower() + ".pyd" for m in USED] + ["qtwebengineprocess.exe"]
    for d, _, fs in os.walk(plugdir):
        if os.path.relpath(d, plugdir).split(os.sep)[0] in PLUGIN_DIRS:
            seeds += [f.lower() for f in fs if f.lower().endswith(".dll")]
    need = set()
    for _ in range(3):           # each pass also keeps the Python module of every Qt library in use (shiboken imports them)
        todo = list(seeds)
        while todo:
            n = todo.pop()
            if n in need or n not in files:
                continue
            need.add(n)
            todo += imports(files[n])
        seeds = [("qt" + n[3:-4] + ".pyd") for n in need if n.startswith("qt6") and n.endswith(".dll")
                 and os.path.dirname(files[n]) == ps6] + list(need)
    gone = []

    def drop(p):
        if os.path.lexists(p):
            gone.append(size(p))
            shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)

    for f in os.listdir(ps6):
        low, p = f.lower(), os.path.join(ps6, f)
        if not os.path.isfile(p) or low in need:
            continue
        if ((low.startswith("qt6") and low.endswith(".dll")) or (low.startswith("qt") and low.endswith(".pyd"))
                or low.startswith(("avcodec", "avformat", "avutil", "swscale", "swresample", "pyside6qml"))
                or (low.endswith(".exe") and low != "qtwebengineprocess.exe")):
            drop(p)
    for d in os.listdir(plugdir) if os.path.isdir(plugdir) else []:
        if d not in PLUGIN_DIRS:
            drop(os.path.join(plugdir, d))
    for d in DROP_DIRS:
        drop(os.path.join(ps6, d))
    tr = os.path.join(ps6, "translations")
    if os.path.isdir(tr):
        for f in os.listdir(tr):
            if f.endswith(".qm"):
                drop(os.path.join(tr, f))
        loc = os.path.join(tr, "qtwebengine_locales")
        if os.path.isdir(loc):
            for f in os.listdir(loc):
                if f not in LOCALES:
                    drop(os.path.join(loc, f))
    res = os.path.join(ps6, "resources")
    if os.path.isdir(res):
        for f in os.listdir(res):
            if ".debug." in f or f.startswith("qtwebengine_devtools_resources"):
                drop(os.path.join(res, f))
    # tkinter / IDLE / turtle: nothing in the island uses them
    for rel in ("Lib/tkinter", "Lib/idlelib", "Lib/turtledemo", "Lib/turtle.py", "tcl", "DLLs/_tkinter.pyd",
                "DLLs/tcl86t.dll", "DLLs/tk86t.dll", "Lib/test"):
        drop(os.path.join(pydir, *rel.split("/")))
    print(f"trim_qt: kept {len(need)} Qt binaries, removed {len(gone)} items, {sum(gone) / 2**20:.0f} MB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(sys.executable))
