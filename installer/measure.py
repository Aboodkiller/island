"""How much RAM does the island take with which features? Starts the installed island once per setup below, waits for
it to settle, and adds up the memory of the island and all its web engine processes. The installer's "How light?"
page shows these numbers. Run with the installed Python:  python\\python.exe measure.py <island folder> <out.json>"""
import json
import os
import re
import statistics
import subprocess
import sys
import time

import psutil

D, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, D)
import island_feats as feats   # noqa: E402

PYW = os.path.join(D, "python", "pythonw.exe")
LOG = os.path.join(D, "island.log")
CALM = dict(motion="calm", glow=False, breathe=False, buddy="off", digits=False, bump=False, rim=False, squig=False, accent=False)
EXTRAS = dict(screen=False, mirror_whatsapp=False, mirror_phone=False, clips=False, devbat=False, shots=False, downloads=False)
RUNS = [
    ("full", dict(ram_mode="full")),
    ("full_no_desk", dict(ram_mode="full", desk=False)),
    ("auto", dict(ram_mode="auto")),                      # this 16 GB machine: no pre-loaded player
    ("auto_calm", dict(ram_mode="auto", **CALM)),
    ("auto_no_extras", dict(ram_mode="auto", **EXTRAS)),
    ("lite_settings_auto", dict(feats.LITE, ram_mode="auto")),
    ("lite", dict(feats.LITE)),
    ("lite_desk", dict(feats.LITE, desk=True)),
]


def tree(p):
    out = {}
    try:
        procs = [p] + p.children(recursive=True)
    except psutil.Error:
        return out
    for q in procs:
        try:
            mi = q.memory_info()
            t = re.search(r"--type=([\w-]+)", " ".join(q.cmdline()))
            kind = "island" if q.pid == p.pid else (t.group(1) if t else q.name())
            o = out.setdefault(kind, [0, 0, 0])
            o[0] += mi.rss
            o[1] += getattr(mi, "private", mi.rss)
            o[2] += 1
        except psutil.Error:
            pass
    return out


def stop(p):
    try:
        for c in p.children(recursive=True):
            c.kill()
        p.kill()
        p.wait(10)
    except psutil.Error:
        pass
    time.sleep(4)


res = {}
for name, st in RUNS:
    with open(os.path.join(D, "island_settings.json"), "w", encoding="utf-8") as f:
        json.dump(st, f)
    with open(os.path.join(D, "island_state.json"), "w", encoding="utf-8") as f:
        json.dump({"setup_seen": True}, f)
    mark = os.path.getsize(LOG) if os.path.exists(LOG) else 0
    proc = subprocess.Popen([PYW, os.path.join(D, "island2.py"), "--no-watchdog"], cwd=D)
    p = psutil.Process(proc.pid)
    ready = False
    for _ in range(90):
        time.sleep(1)
        try:
            with open(LOG, encoding="utf-8", errors="replace") as f:
                f.seek(mark if os.path.getsize(LOG) >= mark else 0)
                if "ui ready in" in f.read():
                    ready = True
                    break
        except OSError:
            pass
    time.sleep(90)                                       # let it settle (widgets, first data, first trims)
    samples = []
    for _ in range(5):
        samples.append(tree(p))
        time.sleep(4)
    stop(p)
    tot_ws = statistics.median(sum(v[0] for v in s.values()) for s in samples) / 2**20
    tot_pr = statistics.median(sum(v[1] for v in s.values()) for s in samples) / 2**20
    last = samples[-1]
    res[name] = dict(ready=ready, settings=st, working_set_mb=round(tot_ws), private_mb=round(tot_pr),
                     parts={k: dict(ws=round(v[0] / 2**20), private=round(v[1] / 2**20), n=v[2]) for k, v in sorted(last.items())})
    print(f"{name:22} ready={ready!s:5}  working set {tot_ws:6.0f} MB  private {tot_pr:6.0f} MB  "
          + "  ".join(f"{k} {v[0] / 2**20:.0f}/{v[1] / 2**20:.0f}x{v[2]}" for k, v in sorted(last.items())), flush=True)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(dict(ram_gb=round(psutil.virtual_memory().total / 2**30, 1), runs=res), f, indent=1)
