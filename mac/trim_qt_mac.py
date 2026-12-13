"""Shrinks Island.app's private Python on a Mac: drops every part of Qt the island never loads.
Usage: python trim_qt_mac.py <python dir>   (run by mac/build_app.sh after pip install, before signing)
Keeps the Qt modules the island imports + the frameworks they link (from `otool -L`), WebEngine's helper and resources
and the English/Arabic locales; removes 3D, QML, charts, multimedia, designer, debug packs and other languages."""
import glob
import os
import re
import shutil
import subprocess
import sys

USED = ["QtCore", "QtGui", "QtNetwork", "QtWebChannel", "QtWebEngineCore", "QtWebEngineWidgets", "QtWidgets", "QtSvg"]
PLUGIN_DIRS = {"platforms", "styles", "imageformats", "iconengines", "tls", "networkinformation", "generic",
               "platforminputcontexts", "permissions"}
LOCALES = {"en-US.pak", "en-GB.pak", "ar.pak"}


def links(path):
    try:
        out = subprocess.run(["otool", "-L", path], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return set()
    return set(re.findall(r"(Qt\w+)\.framework", out))


def size(p):
    if os.path.isfile(p) or os.path.islink(p):
        return os.path.getsize(p) if os.path.isfile(p) else 0
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs
               if os.path.isfile(os.path.join(d, f)))


def main(pydir):
    sp = glob.glob(os.path.join(pydir, "lib", "python3.*", "site-packages"))[0]
    ps6 = os.path.join(sp, "PySide6")
    qt = os.path.join(ps6, "Qt")
    lib, plug = os.path.join(qt, "lib"), os.path.join(qt, "plugins")
    if not os.path.isdir(lib):
        sys.exit(f"no Qt frameworks in {lib}")
    mods = {os.path.basename(p).split(".")[0]: p for p in glob.glob(os.path.join(ps6, "Qt*.so"))}
    need, todo = set(), []
    for m in USED:
        if m in mods:
            todo += list(links(mods[m]))
    todo += ["QtWebEngineCore"]
    for d in PLUGIN_DIRS:
        for f in glob.glob(os.path.join(plug, d, "*.dylib")):
            todo += list(links(f))
    while todo:
        n = todo.pop()
        if n in need:
            continue
        cands = [os.path.join(lib, n + ".framework", n)] + glob.glob(os.path.join(lib, n + ".framework", "Versions", "*", n))
        fw = next((c for c in cands if os.path.isfile(c)), None)   # pip drops the framework symlinks: Versions/A/<name>
        if fw is None:
            continue
        need.add(n)
        todo += list(links(fw))
    if "QtCore" not in need or "QtWebEngineCore" not in need:
        sys.exit(f"trim_qt_mac: dependency scan found {sorted(need)} - not trimming (it would break Qt)")
    keep_mods = set(USED) | need                 # shiboken imports the Python module of every Qt library in use
    gone = []

    def drop(p):
        if os.path.lexists(p):
            gone.append(size(p))
            shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)

    for f in os.listdir(lib):
        if f.endswith(".framework") and f[:-10] not in need:
            drop(os.path.join(lib, f))
    for m, p in mods.items():
        if m not in keep_mods:
            drop(p)
            drop(p.replace(".abi3.so", ".pyi"))
    for d in os.listdir(plug) if os.path.isdir(plug) else []:
        if d not in PLUGIN_DIRS:
            drop(os.path.join(plug, d))
    for d in ("qml", "metatypes", "translations"):
        if d != "translations":
            drop(os.path.join(qt, d))
    for f in glob.glob(os.path.join(qt, "translations", "*.qm")):
        drop(f)
    for loc in glob.glob(os.path.join(lib, "QtWebEngineCore.framework", "**", "qtwebengine_locales"), recursive=True) + \
            glob.glob(os.path.join(qt, "translations", "qtwebengine_locales")):
        for f in os.listdir(loc):
            if f not in LOCALES:
                drop(os.path.join(loc, f))
    for f in glob.glob(os.path.join(lib, "QtWebEngineCore.framework", "**", "*.pak"), recursive=True):
        if ".debug." in os.path.basename(f) or "devtools" in os.path.basename(f):
            drop(f)
    for d in ("include", "glue", "typesystems", "scripts", "doc", "examples", "assistant", "designer", "linguist",
              "lupdate", "Designer.app", "Assistant.app", "Linguist.app"):
        drop(os.path.join(ps6, d))
    for rel in ("lib/python3.*/tkinter", "lib/python3.*/idlelib", "lib/python3.*/turtledemo", "lib/python3.*/test",
                "lib/python3.*/lib-dynload/_tkinter*", "lib/libtcl*", "lib/libtk*", "lib/tcl*", "lib/tk*"):
        for p in glob.glob(os.path.join(pydir, rel)):
            drop(p)
    print(f"trim_qt_mac: kept {len(need)} Qt frameworks ({', '.join(sorted(need))}), removed {len(gone)} items, "
          f"{sum(gone) / 2**20:.0f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
