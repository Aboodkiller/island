"""Shrinks Island.app's private Python on a Mac: drops every part of Qt the island never loads.
Usage: python trim_qt_mac.py <python dir>   (run by mac/build_app.sh after pip install, before signing)
Keeps the Qt modules the island imports + the frameworks they link (from `otool -L`), WebEngine's helper and resources
and the English/Arabic locales; removes 3D, QML, charts, multimedia, designer, debug packs and other languages."""
import glob
import os
import re
import shutil
import struct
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


CPU = {"arm64": 0x0100000C, "x86_64": 0x01000007}
TOOLS = {"qmlls", "qmlformat", "qmllint", "lupdate", "lrelease", "balsam", "balsamui", "qsb", "svgtoqml", "rcc", "uic",
         "designer", "assistant", "linguist", "qmlcachegen", "qmlimportscanner", "qmltyperegistrar"}


def thin(path, arch):
    """A universal (fat) Mach-O file -> just the slice this Mac runs, like `lipo -thin`. Returns bytes saved."""
    try:
        with open(path, "rb") as f:
            head = f.read(8)
            if len(head) < 8:
                return 0
            magic, n = struct.unpack(">II", head)
            if magic not in (0xCAFEBABE, 0xCAFEBABF) or not 0 < n < 20:     # 0xCAFEBABE is also a Java class file
                return 0
            wide = magic == 0xCAFEBABF
            total = os.fstat(f.fileno()).st_size
            slices = []
            for _ in range(n):
                if wide:
                    cpu, _sub, off, size_, _al, _r = struct.unpack(">iiQQII", f.read(32))
                else:
                    cpu, _sub, off, size_, _al = struct.unpack(">iiIII", f.read(20))
                if off + size_ > total:
                    return 0
                slices.append((cpu, off, size_))
            pick = next((s for s in slices if s[0] == CPU[arch]), None)
            if pick is None:
                return 0
            f.seek(pick[1])
            data = f.read(pick[2])
    except OSError:
        return 0
    mode = os.stat(path).st_mode
    tmp = path + ".thin"
    with open(tmp, "wb") as o:
        o.write(data)
    os.chmod(tmp, mode)
    os.replace(tmp, path)
    return total - len(data)


def thin_tree(root, arch):
    saved = 0
    for d, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            if not os.path.islink(p):
                saved += thin(p, arch)
    return saved


def same_tree(a, b):
    import filecmp
    c = filecmp.dircmp(a, b)
    if c.left_only or c.right_only or c.diff_files or c.funny_files:
        return False
    if any(not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False) for f in c.common_files):
        return False
    return all(same_tree(os.path.join(a, s), os.path.join(b, s)) for s in c.common_dirs)


def framework_links(lib):
    """pip can't install symlinks, so every framework carries a second copy of its Resources (WebEngine's is ~70 MB).
    Put the standard layout back: Versions/Current -> A, and Resources -> Versions/Current/Resources."""
    saved = 0
    for fw in glob.glob(os.path.join(lib, "*.framework")):
        vers = [v for v in glob.glob(os.path.join(fw, "Versions", "*")) if os.path.basename(v) != "Current"]
        if len(vers) != 1:
            continue
        cur = os.path.join(fw, "Versions", "Current")
        if not os.path.lexists(cur):
            os.symlink(os.path.basename(vers[0]), cur)
        top, inner = os.path.join(fw, "Resources"), os.path.join(vers[0], "Resources")
        if os.path.isdir(top) and not os.path.islink(top) and os.path.isdir(inner) and same_tree(top, inner):
            saved += size(top)
            shutil.rmtree(top)
            os.symlink(os.path.join("Versions", "Current", "Resources"), top)
    return saved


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
    for f in os.listdir(ps6):                   # Qt's developer tools (qmlls, lupdate, ...) and the type stubs
        p = os.path.join(ps6, f)
        if f in TOOLS or f.endswith(".pyi"):
            drop(p)
    drop(os.path.join(qt, "libexec"))
    linked = " ".join(subprocess.run(["otool", "-L", b], capture_output=True, text=True).stdout
                      for b in glob.glob(os.path.join(lib, "*.framework", "Versions", "*", "Qt*")) +
                      glob.glob(os.path.join(plug, "*", "*.dylib")) if os.path.isfile(b))
    if "libav" not in linked and "libsw" not in linked:   # FFmpeg is only for QtMultimedia (WebEngine has its own)
        for f in glob.glob(os.path.join(lib, "libav*.dylib")) + glob.glob(os.path.join(lib, "libsw*.dylib")):
            drop(f)
    arch = os.uname().machine if os.uname().machine in CPU else None
    if arch and os.environ.get("ISLAND_UNIVERSAL") != "1":
        other = "x86_64" if arch == "arm64" else "arm64"
        for f in glob.glob(os.path.join(lib, "QtWebEngineCore.framework", "**", f"v8_context_snapshot.{other}.bin"),
                           recursive=True):
            drop(f)
        thinned = thin_tree(pydir, arch)
        gone.append(thinned)
        print(f"trim_qt_mac: {arch} only, {thinned / 2**20:.0f} MB of other-Mac code removed")
    gone.append(framework_links(lib))
    print(f"trim_qt_mac: kept {len(need)} Qt frameworks ({', '.join(sorted(need))}), removed {len(gone)} items, "
          f"{sum(gone) / 2**20:.0f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
