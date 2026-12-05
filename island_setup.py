"""island_setup.py - Island Setup: make the island yours without an AI.

A small window that asks a few questions and writes the answers into the island's own files:
  plans/health.json     fixed blocks (classes, work, trips), meals, water, vitamins, gym
  plans/study.json      the study plan (subjects, lessons, which days, exam date)
  island_config.json    your city (weather + prayer times) and the prayer calculation method
  island_settings.json  weather / prayer times on or off
  life.json             the one big thing the island counts down to
Before it changes a file it copies it to backups/setup-<time>/. Run it again any time: it starts from what's there.
If the island is running it's told to reload (and to restart once if the city changed).

  pythonw island_setup.py              the window
  python  island_setup.py --selftest   fills every step in a scratch copy and checks the island can read the result
  python  island_setup.py --home DIR   work on the island in DIR (default: this file's folder)
  python  island_setup.py --dump-page F  write the page to F (for looking at it in a browser)
"""
import copy
import datetime as dt
import json
import os
import re
import shutil
import sys
import threading
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
APP_ID = "abood-island2"                    # the island's single-instance socket (island2.py APP_ID)
SETUP_ID = "island-setup"
UA = {"User-Agent": "island-setup"}

KINDS = {                                   # setup type -> (plan kind, plan category)
    "class": ("class", "U"), "online": ("online", "U"), "work": ("class", "U"),
    "trip": ("commute", "T"), "break": ("break", "E")}
SUBJECT_SLOTS = [("P", "#60a5fa"), ("M", "#a78bfa"), ("B", "#a3e635"), ("H", "#f472b6")]   # island_core SUBJECT_EN keys
METHODS = [(23, "Jordan · Ministry of Awqaf"), (4, "Umm al-Qura · Makkah"), (5, "Egyptian Authority"),
           (3, "Muslim World League"), (2, "ISNA · North America"), (1, "Karachi"), (16, "Dubai"),
           (8, "Gulf region"), (9, "Kuwait"), (10, "Qatar"), (13, "Turkey · Diyanet"), (21, "Morocco"),
           (19, "Algeria"), (18, "Tunisia"), (17, "Malaysia · JAKIM"), (20, "Indonesia · Kemenag"),
           (11, "Singapore"), (12, "France · UOIF"), (14, "Russia"), (15, "Moonsighting Committee"),
           (22, "Portugal"), (7, "Tehran")]
COUNTRY_METHOD = {"JO": 23, "PS": 23, "SA": 4, "YE": 4, "EG": 5, "SD": 5, "LY": 5, "SY": 5, "LB": 5, "IQ": 3,
                  "AE": 16, "BH": 8, "OM": 8, "KW": 9, "QA": 10, "TR": 13, "MA": 21, "DZ": 19, "TN": 18,
                  "MY": 17, "ID": 20, "SG": 11, "FR": 12, "RU": 14, "US": 2, "CA": 2, "GB": 15, "PT": 22,
                  "IR": 7, "PK": 1, "IN": 1, "BD": 1, "AF": 1}
DEFAULT_CITY = ["Amman", 31.95, 35.93]


# ============================================================== small helpers
def today():
    return dt.date.today()


def hhmm(v, default=None):
    """'9:5' / '09:05' / '9.05' -> '09:05'; anything else -> default."""
    m = re.match(r"^\s*(\d{1,2})[:.](\d{1,2})\s*$", str(v or ""))
    if not m or int(m[1]) > 23 or int(m[2]) > 59:
        return default
    return f"{int(m[1]):02d}:{int(m[2]):02d}"


def iso(v):
    """'2027-01-15' -> '2027-01-15' if it's a real date, else ''."""
    try:
        return dt.date.fromisoformat(str(v or "").strip()).isoformat()
    except ValueError:
        return ""


def num(v, default):
    """int from a hand-edited file, or the default."""
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return default


def same(prev, key, new):
    """The file's own value when the page sent back the same thing (spacing, order of days): untouched stays untouched."""
    old = prev.get(key)
    if isinstance(new, list) and isinstance(old, list):
        return old if sorted(map(str, old)) == sorted(map(str, new)) else new
    return old if old is not None and re.sub(r"\s+", " ", str(old)).strip() == re.sub(r"\s+", " ", str(new)).strip() else new


def daylist(v):
    out = sorted({str(int(d)) for d in (v or []) if str(d).strip().isdigit() and 0 <= int(d) <= 6}, key=int)
    return out


def clean(s, n=80):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:n]


def slug(s, used, prefix="x"):
    base = re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")[:24] or prefix
    k, i = base, 2
    while k in used:
        k, i = f"{base}-{i}", i + 1
    used.add(k)
    return k


class Home:
    """The island folder Setup works on."""
    def __init__(self, path):
        self.dir = os.path.abspath(path)
        self.stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        self.backed = set()

    def p(self, *rel):
        return os.path.join(self.dir, *rel)

    def read(self, rel, default):
        try:
            with open(self.p(*rel.split("/")), encoding="utf-8") as f:
                v = json.load(f)
            return v if isinstance(v, type(default)) else copy.deepcopy(default)
        except Exception:
            return copy.deepcopy(default)

    def write(self, rel, obj):
        path = self.p(*rel.split("/"))
        if os.path.exists(path) and rel not in self.backed:      # the file as it was, once per Setup session
            dst = self.p("backups", f"setup-{self.stamp}", *rel.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(path, dst)
            self.backed.add(rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
        return rel


# ============================================================== reading what's there
def is_template(health):
    return str(health.get("updated_by", "")).strip().lower() == "template"


def _example(x):
    t = " ".join(str(x.get(k, "")) for k in ("id", "title", "name", "text")).lower()
    return "example" in t or "replace me" in t


def block_type(x):
    """Setup's type for a schedule block (class / online / work / trip / break)."""
    if x.get("setup_type") in KINDS:
        return x["setup_type"]
    kind, cat = x.get("kind", "class"), x.get("cat", "U")
    return "trip" if cat == "T" or kind == "commute" else "break" if cat == "E" or kind == "break" else "online" if kind == "online" else "class"


def norm(t):
    return re.sub(r"\s+", " ", str(t or "")).strip().lower()


def editable_subjects(s):
    """Subjects Setup edits: P/M/B/H with a lesson list. Others (a 'repeat' review block, extra keys) stay as they are."""
    subj = s.get("subjects", {}) or {}
    return [k for k, _c in SUBJECT_SLOTS if isinstance(subj.get(k), dict) and "repeat" not in subj[k]]


def week_locked(s):
    """A study week set up by hand (mock days, a mock start date, review blocks, extra subjects): Setup leaves it alone."""
    subj = s.get("subjects", {}) or {}
    rh = s.get("rhythm") or {}
    extra = [k for k in subj if k not in editable_subjects(s)]
    return bool(rh.get("mock")) or bool(s.get("mock_start")) or bool(extra)


def load_all(home):
    """Everything the page shows, in the page's own shapes."""
    h = home.read("plans/health.json", {})
    s = home.read("plans/study.json", {})
    cfg = home.read("island_config.json", {})
    st = home.read("island_settings.json", {})
    life = home.read("life.json", {})
    tpl = is_template(h)

    city = cfg.get("city") if isinstance(cfg.get("city"), list) and len(cfg.get("city")) == 3 else None
    place = dict(city=dict(name=city[0], lat=city[1], lon=city[2]) if city else None,
                 default_city=DEFAULT_CITY[0], method=num(cfg.get("prayer_method"), 23),
                 weather=bool(st.get("weather", False)), prayer=bool(st.get("prayer", True)))

    week = []
    for x in h.get("schedule", []) or []:
        if not isinstance(x, dict) or (tpl and _example(x)) or (tpl and x.get("id") == "trip-example"):
            continue
        week.append(dict(id=x.get("id", ""), type=block_type(x), title=x.get("title", ""), where=x.get("where", ""),
                         days=daylist(x.get("days")), start=hhmm(x.get("start"), ""), end=hhmm(x.get("end"), ""),
                         remind=bool(x.get("remind", False))))

    w = h.get("water", {}) or {}
    win = w.get("window") or ["09:00", "23:00"]
    meals = [dict(id=m.get("id", ""), name=m.get("name", ""), time=hhmm(m.get("time"), ""),
                  text="" if "replace me" in str(m.get("text", "")) else m.get("text", ""))
             for m in (h.get("meals") or []) if isinstance(m, dict)]
    vits = [dict(id=v.get("id", ""), name=v.get("name", ""), dose=v.get("dose", ""), time=hhmm(v.get("time"), ""))
            for v in (h.get("vitamins") or []) if isinstance(v, dict)]
    food = dict(water=dict(goal_l=round(num(w.get("goal_ml"), 3000) / 1000, 2), every=max(0, num(w.get("remind_every_min"), 60)),
                           start=hhmm(win[0], "09:00"), end=hhmm(win[1] if len(win) > 1 else "", "23:00")),
                meals=meals, vitamins=vits)

    wo = h.get("workouts", {}) or {}
    sess = wo.get("sessions", {}) or {}
    order = [k for k in (wo.get("cycle") or []) if k in sess] + [k for k in sess if k not in (wo.get("cycle") or [])]
    sessions = []
    for k in order:
        x = sess.get(k) or {}
        lines = []
        for e in x.get("exercises", []) or []:
            sets = str(e.get("sets", "")).strip()
            lines.append(f"{e.get('name', '')}{'  ' + sets if sets else ''}".strip())
        sessions.append(dict(id=k, name=str(x.get("name", "")).replace(" (example)", ""), exercises="\n".join(lines)))
    walk = wo.get("walk") or {}
    gym = dict(on=bool(wo.get("gym_days")) and not tpl, days=daylist(wo.get("gym_days")) or ["0", "2", "4"],
               time=hhmm(wo.get("time"), "19:00"), length=num(wo.get("length_min"), 60) or 60, sessions=sessions,
               walk=dict(on=bool(walk.get("days")) and not tpl, days=daylist(walk.get("days")) or ["1", "3", "5"],
                         text=walk.get("text") or "Walk 30 min"))

    subj = s.get("subjects", {}) or {}
    edit = editable_subjects(s)
    subjects = []
    for key in edit:
        x = subj[key]
        its = [i for i in (x.get("items") or []) if isinstance(i, dict)]
        subjects.append(dict(key=key, name=x.get("name", ""), hours=str((s.get("hours") or {}).get(key, "1.5h")),
                             lessons="\n".join(re.sub(r"[\r\n]+", " ", str(i.get("text", ""))) for i in its),
                             done=[re.sub(r"[\r\n]+", " ", str(i.get("text", ""))) for i in its if i.get("done")]))
    plan = {}
    rc, tm = (s.get("rhythm") or {}).get("content") or {}, s.get("times") or {}
    for d in [str(i) for i in range(7)]:
        keys, times = rc.get(d) or [], tm.get(d) or []
        plan[d] = [dict(key=k, time=hhmm(times[i] if i < len(times) else "", "")) for i, k in enumerate(keys) if k in subj]
    locked = week_locked(s)
    extra = [dict(key=k, name=str((subj.get(k) or {}).get("name") or k)) for k in subj if k not in edit]
    study = dict(on=bool(subj), exam_name=s.get("exam_name", ""), exam_day=iso(s.get("exam_day")),
                 subjects=subjects, plan=plan, locked=locked, extra=extra)

    big = life.get("big") if isinstance(life.get("big"), dict) else {}
    extras = dict(big=dict(title=big.get("title", ""), date=iso(big.get("date"))))

    perf = load_perf(st)
    return dict(template=tpl, place=place, week=week, food=food, gym=gym, study=study, extras=extras, perf=perf,
                methods=[dict(id=i, name=n) for i, n in METHODS], slots=[dict(key=k, color=c) for k, c in SUBJECT_SLOTS])


def _feats():
    sys.path.insert(0, HERE)
    import island_feats
    return island_feats


def load_perf(st):
    """Speed & RAM: the island's memory mode + which features are on, with the RAM each adds."""
    f = _feats()
    vals = dict(f.DEFAULTS, **st)
    try:
        import psutil
        gb = round(psutil.virtual_memory().total / 2**30)
    except Exception:
        gb = 0
    return dict(edition=vals.get("profile", "full"), mode=vals.get("ram_mode", "auto"), on={x["id"]: f.feature_on(vals, x) for x in f.FEATURES}, ram_gb=gb,
                base=f.BASE_MB, features=[dict(id=x["id"], t=x["t"], d=x["d"], mb=x["mb"], mb_lite=x.get("mb_lite", x["mb"]))
                                          for x in f.FEATURES],
                presets={k: dict(mode=m, set=v) for k, (m, v) in f.PRESETS.items()})


# ============================================================== writing each step
def _detemplate(h):
    """The first time Setup saves a fresh copy's health plan: the examples go, so the island matches what the page showed
    (no example classes, no 'replace me' meal text, gym and walks off until you turn them on). Example workouts stay as
    a starting point in the gym step."""
    if not is_template(h):
        return
    h["schedule"] = [x for x in (h.get("schedule") or []) if isinstance(x, dict) and not _example(x)]
    for m in h.get("meals") or []:
        if isinstance(m, dict) and "replace me" in str(m.get("text", "")):
            m["text"] = ""
    wo = h.setdefault("workouts", {})
    wo["gym_days"] = []
    wo.pop("walk", None)


def _stamp(plan):
    plan["updated"] = today().isoformat()
    plan["updated_by"] = "Island Setup"


def save_place(home, p, running):
    """-> (changed files, island commands, needs restart)"""
    cfg = home.read("island_config.json", {})
    before = (cfg.get("city"), cfg.get("prayer_method"))
    c = p.get("city")
    if isinstance(c, dict) and c.get("name"):
        cfg["city"] = [clean(c["name"], 60), round(float(c["lat"]), 4), round(float(c["lon"]), 4)]
    cfg["prayer_method"] = num(p.get("method"), num(cfg.get("prayer_method"), 23))
    files, cmds = [], []
    restart = (cfg.get("city"), cfg.get("prayer_method")) != before
    if restart or not os.path.exists(home.p("island_config.json")):
        files.append(home.write("island_config.json", cfg))
    want = {"weather": bool(p.get("weather")), "prayer": bool(p.get("prayer"))}
    if running:
        cmds += [{"do": "set", "k": k, "v": v} for k, v in want.items()]
    else:
        st = home.read("island_settings.json", {})
        if any(st.get(k) != v for k, v in want.items()):
            st.update(want)
            files.append(home.write("island_settings.json", st))
    return files, cmds, restart


def save_week(home, rows, running):
    h = home.read("plans/health.json", {})
    _detemplate(h)
    old = {x.get("id"): x for x in (h.get("schedule") or []) if isinstance(x, dict)}
    used, out = set(), []
    for r in rows or []:
        title, start, end = clean(r.get("title"), 80), hhmm(r.get("start")), hhmm(r.get("end"))
        days = daylist(r.get("days"))
        if not title or not start or not end or not days:
            continue
        typ = r.get("type") if r.get("type") in KINDS else "class"
        rid = str(r.get("id") or "")
        rid = rid if rid and rid not in used and rid in old else slug(title, used | set(old), "block")
        used.add(rid)
        prev = old.get(rid) or {}
        x = dict(prev)
        if prev and block_type(prev) == typ:              # same type as before: its own kind and colour stay
            kind, cat = prev.get("kind", KINDS[typ][0]), prev.get("cat", KINDS[typ][1])
        else:
            kind, cat = KINDS[typ]
            x["setup_type"] = typ
        x.update(id=rid, kind=kind, cat=cat, title=same(prev, "title", title), days=same(prev, "days", days),
                 start=same(prev, "start", start), end=same(prev, "end", end))
        if r.get("remind") or "remind" in prev:
            x["remind"] = bool(r.get("remind"))
        where = clean(r.get("where"), 60)
        if where or "where" in prev:
            x["where"] = same(prev, "where", where)
        out.append(x)
    h["schedule"] = out
    _stamp(h)
    return [home.write("plans/health.json", h)], [], False


def save_food(home, p, running):
    h = home.read("plans/health.json", {})
    _detemplate(h)
    w = h.setdefault("water", {})
    wa = p.get("water") or {}
    try:
        ml = float(wa.get("goal_l", 3)) * 1000
        if abs(ml - num(w.get("goal_ml"), 0)) >= 20:        # moved the slider (it rounds): else the exact old goal stays
            w["goal_ml"] = max(500, min(8000, int(round(ml / 50) * 50)))
    except (TypeError, ValueError):
        w.setdefault("goal_ml", 3000)
    w["remind_every_min"] = max(0, num(wa.get("every"), 60))           # 0 = no reminders
    w["window"] = [hhmm(wa.get("start"), "09:00"), hhmm(wa.get("end"), "23:00")]
    w.setdefault("chips_ml", [250, 500, 1000])

    old = {m.get("id"): m for m in (h.get("meals") or []) if isinstance(m, dict)}
    used, meals = set(), []
    for m in p.get("meals") or []:
        name, t = clean(m.get("name"), 60), hhmm(m.get("time"))
        if not name or not t:
            continue
        mid = str(m.get("id") or "")
        mid = mid if mid in old and mid not in used else slug("m" + str(len(meals) + 1), used | set(old), "m")
        used.add(mid)
        x = dict(old.get(mid) or {})
        x.update(id=mid, name=same(x, "name", name), time=same(x, "time", t), text=same(x, "text", clean(m.get("text"), 300)))
        meals.append(x)
    meals.sort(key=lambda x: x["time"])
    h["meals"] = meals

    oldv = {v.get("id"): v for v in (h.get("vitamins") or []) if isinstance(v, dict)}
    usedv, vits = set(), []
    for v in p.get("vitamins") or []:
        name, t = clean(v.get("name"), 60), hhmm(v.get("time"))
        if not name or not t:
            continue
        vid = str(v.get("id") or "")
        vid = vid if vid in oldv and vid not in usedv else slug(name, usedv | set(oldv), "vit")
        usedv.add(vid)
        x = dict(oldv.get(vid) or {})
        x.update(id=vid, name=same(x, "name", name), dose=same(x, "dose", clean(v.get("dose"), 120)), time=same(x, "time", t))
        vits.append(x)
    h["vitamins"] = vits
    _stamp(h)
    return [home.write("plans/health.json", h)], [], False


EX_RE = re.compile(r"^(.*?)[\s:—–-]*\b(\d+\s*[x×]\s*\d+(?:\s*[–-]\s*\d+)?)\s*$", re.I)


def parse_exercise(line):
    """'Bench press 3x8-10' -> ('Bench press', '3×8–10'); 'Plank' -> ('Plank', '')."""
    line = clean(line, 60)
    m = EX_RE.match(line)
    if m and m[1].strip():
        sets = re.sub(r"\s+", "", m[2]).replace("x", "×").replace("X", "×").replace("-", "–")
        return m[1].strip(), sets
    return line, ""


def save_gym(home, p, running):
    h = home.read("plans/health.json", {})
    tpl = is_template(h)
    _detemplate(h)
    wo = h.setdefault("workouts", {})
    old = wo.get("sessions", {}) or {}
    sessions, cycle = {}, []
    letters = [chr(ord("A") + i) for i in range(26)]
    for sx in (p.get("sessions") or [])[:12]:
        name = clean(sx.get("name"), 60)
        lines = [x for x in str(sx.get("exercises") or "").splitlines() if x.strip()]
        if not lines:
            continue
        sid = str(sx.get("id") or "")
        if not (sid in old and sid not in sessions):           # a new workout: the next letter nobody used before
            sid = next(k for k in letters if k not in sessions and (k not in old or "(example)" in str(old[k].get("name", ""))))
        oldex = {e.get("name"): e for e in (old.get(sid) or {}).get("exercises", []) if isinstance(e, dict)}
        exs, used = [], set()
        for j, ln in enumerate(lines[:25]):
            nm, sets = parse_exercise(ln)
            e = dict(oldex.get(nm) or {})                        # same exercise as before: keeps its id, RIR, load
            eid = e.get("id") if e.get("id") and e.get("id") not in used else f"{sid}-{j + 1}"
            while eid in used:
                eid += "b"
            used.add(eid)
            e.update(id=eid, name=same(e, "name", nm), sets=same(e, "sets", sets))
            e.setdefault("rir", "")
            e.setdefault("load", "")
            exs.append(e)
        sessions[sid] = dict(old.get(sid) or {}, exercises=exs)
        sessions[sid]["name"] = same(sessions[sid], "name", name or f"Workout {sid}")
        cycle.append(sid)
    on = bool(p.get("on")) and bool(sessions)
    wo["gym_days"] = same(wo, "gym_days", daylist(p.get("days"))) if on else []
    wo["time"] = hhmm(p.get("time"), "19:00")
    wo["length_min"] = max(15, min(240, num(p.get("length"), 60)))
    if sessions or tpl:
        wo["sessions"], wo["cycle"] = sessions, cycle
    if set(cycle) != set((wo.get("cycle") or [])):
        wo["cycle_offset"] = 0
    wo.setdefault("cycle_offset", 0)
    wo.setdefault("optional_days", [])
    wk = p.get("walk") or {}
    if wk.get("on"):
        prev = wo.get("walk") or {}
        wo["walk"] = dict(prev, text=same(prev, "text", clean(wk.get("text"), 60) or "Walk 30 min"),
                          sub=prev.get("sub", "whenever you feel like it"), days=same(prev, "days", daylist(wk.get("days"))))
    else:
        wo.pop("walk", None)
    _stamp(h)
    return [home.write("plans/health.json", h)], [], False


def save_study(home, p, running):
    s = home.read("plans/study.json", {})
    if not p.get("on"):
        if not s.get("subjects"):
            return [], [], False
        s["subjects"], s["hours"], s["times"] = {}, {}, {}
        s["rhythm"] = dict(s.get("rhythm") or {}, content={}, mock={})
        s.pop("mock_start", None)
        _stamp(s)
        return [home.write("plans/study.json", s)], [], False
    locked = week_locked(s)                     # decided from the file, not the page
    if clean(p.get("exam_name")) or "exam_name" in s:
        s["exam_name"] = same(s, "exam_name", clean(p.get("exam_name"), 60))
    s["exam_day"] = iso(p.get("exam_day")) if iso(p.get("exam_day")) != iso(s.get("exam_day")) else s.get("exam_day", "")
    keys = [k for k, _c in SUBJECT_SLOTS]
    old = s.get("subjects", {}) or {}
    keep = {k: v for k, v in old.items() if k not in editable_subjects(s)}       # review blocks, extra subjects
    subjects, hours = {}, {k: v for k, v in (s.get("hours") or {}).items() if k in keep}
    for sx in (p.get("subjects") or [])[:len(keys)]:
        key = sx.get("key") if sx.get("key") in keys and sx.get("key") not in subjects and sx.get("key") not in keep \
            else next((k for k in keys if k not in subjects and k not in keep), None)
        name = clean(sx.get("name"), 40)
        if not key or not name or (locked and key not in old):
            continue
        prev = [dict(i) for i in (old.get(key) or {}).get("items", []) if isinstance(i, dict)]
        taken, items, n = set(), [], 0
        for ln in [clean(x, 300) for x in str(sx.get("lessons") or "").splitlines() if x.strip()][:600]:
            hit = next((i for i, it in enumerate(prev) if i not in taken and norm(it.get("text")) == norm(ln)), None)
            if hit is None:                            # long texts were cut to 300 on the way: match the start
                hit = next((i for i, it in enumerate(prev) if i not in taken and len(ln) == 300
                            and norm(it.get("text")).startswith(norm(ln))), None)
            if hit is not None:                        # same lesson as before: keeps its id, done date and phase
                taken.add(hit)
                items.append(prev[hit])
                continue
            ids = {it.get("id") for it in prev} | {it.get("id") for it in items}
            while True:
                n += 1
                iid = f"{key}{n:02d}"
                if iid not in ids:
                    break
            items.append(dict(id=iid, text=ln, phase="content", done=None))
        subjects[key] = dict(old.get(key) or {}, items=items)
        subjects[key]["name"] = same(subjects[key], "name", name)
        hr = str(sx.get("hours") or "1.5h").strip().lower()
        hours[key] = hr if re.match(r"^\d+(\.\d+)?h$|^\d+m$", hr) else "1.5h"
    if locked:                                  # the week stays exactly as it was set up
        for k in old:
            if k not in subjects and k not in keep:
                subjects[k] = old[k]
                if k in (s.get("hours") or {}):
                    hours[k] = s["hours"][k]
        s["subjects"] = dict(subjects, **keep)
        s["hours"] = hours
    else:
        content, times = {}, {}
        for d in [str(i) for i in range(7)]:
            rows = [r for r in ((p.get("plan") or {}).get(d) or []) if r.get("key") in subjects and hhmm(r.get("time"))]
            rows.sort(key=lambda r: hhmm(r.get("time")))
            if rows:
                content[d] = [r["key"] for r in rows]
                times[d] = [hhmm(r["time"]) for r in rows]
        s["subjects"], s["hours"], s["times"] = dict(subjects, **keep), hours, times
        s["rhythm"] = dict(s.get("rhythm") or {}, content=content)
        s["rhythm"].setdefault("mock", {})
    s.setdefault("checkpoints", {})
    _stamp(s)
    return [home.write("plans/study.json", s)], [], False


def save_extras(home, p, running):
    b = p.get("big") or {}
    title, date = clean(b.get("title"), 40), iso(b.get("date"))
    life = home.read("life.json", {})
    cur = life.get("big") if isinstance(life.get("big"), dict) else {}
    if (cur.get("title", ""), cur.get("date", "")) == (title, date):
        return [], [], False
    if running:
        return [], [{"do": "big", "title": title if date else "", "date": date}], False
    if title and date:
        life["big"] = dict(title=title, date=date)
    else:
        life.pop("big", None)
    for k in ("deadlines", "countdowns", "todo"):
        life.setdefault(k, [])
    life.setdefault("habits", [])
    return [home.write("life.json", life)], [], False


def _tery_plans(home):
    """Tery has no planner: a fresh copy's example plans are emptied (the same as island_feats.tery_plans)."""
    h = home.read("plans/health.json", {})
    if not is_template(h):
        return
    h.update(schedule=[], meals=[], vitamins=[], updated_by="Tery (no planner)")
    wo = h.setdefault("workouts", {})
    wo.update(gym_days=[], optional_days=[])
    wo.pop("walk", None)
    h.setdefault("water", {})["goal_ml"] = 0
    home.write("plans/health.json", h)


def save_perf(home, p, running):
    f = _feats()
    mode = p.get("mode") if p.get("mode") in ("auto", "lite", "full") else "auto"
    st = home.read("island_settings.json", {})
    cur = dict(f.DEFAULTS, **st)
    changed = {"ram_mode": mode} if cur.get("ram_mode", "auto") != mode else {}
    ed = p.get("edition") if p.get("edition") in ("full", "tery") else cur.get("profile", "full")
    if ed != cur.get("profile", "full"):                 # Tery (no planner) <-> Everything
        changed.update({k: v for k, v in (f.TERY if ed == "tery" else f.FULL_BACK).items() if cur.get(k) != v})
        if ed == "tery":
            _tery_plans(home)
    for x in f.FEATURES:                         # only features switched on/off change (their own sub-choices stay)
        want = bool((p.get("on") or {}).get(x["id"], f.feature_on(cur, x)))
        if want != f.feature_on(cur, x):
            changed.update({k: v for k, v in (x["on"] if want else x["off"]).items() if cur.get(k) != v})
    if not changed:
        return [], [], False
    restart = "ram_mode" in changed                      # the web engine's switches are set at start
    if running:
        return [], [{"do": "set", "k": k, "v": v} for k, v in changed.items()], restart
    st.update(changed)
    return [home.write("island_settings.json", st)], [], False


SAVERS = dict(place=save_place, week=save_week, food=save_food, gym=save_gym, study=save_study, extras=save_extras,
              speed=save_perf)


def save_section(home, name, payload, running):
    """-> dict(ok, files, cmds, restart, msg)"""
    try:
        files, cmds, restart = SAVERS[name](home, payload or {}, running)
        return dict(ok=True, files=files, cmds=cmds, restart=restart, msg="")
    except Exception as e:                                   # the page shows it; nothing half-written (tmp + replace)
        return dict(ok=False, files=[], cmds=[], restart=False, msg=f"{type(e).__name__}: {e}")


def geocode(q):
    """Open-Meteo's free city search (no key) -> [{name, area, country, cc, lat, lon}]"""
    url = "https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode(dict(name=q, count=8, language="en", format="json"))
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=12) as r:
        j = json.load(r)
    out = []
    for x in j.get("results") or []:
        cc = x.get("country_code", "")
        out.append(dict(name=x.get("name", ""), area=x.get("admin1", ""), country=x.get("country", ""), cc=cc,
                        lat=x.get("latitude"), lon=x.get("longitude"), method=COUNTRY_METHOD.get(cc, 3)))
    return out


# ============================================================== check: can the island read what Setup wrote?
def verify(home):
    """Loads the written plans with the island's own code (island_core) and builds every weekday. -> list of problems."""
    probs = []
    sys.path.insert(0, HERE)
    try:
        import island_core as core
    except Exception as e:
        return [f"can't import island_core: {e}"]
    try:
        h = core.Health(home.p("plans", "health.json"))
        s = core.Study(home.p("plans", "study.json"))
        h.load()
        s.load()
        t = today()
        for i in range(7):
            d = t + dt.timedelta(days=i)
            h.raw_tasks(d, t)
            h.blocks(d)
            s.tasks_for(d, t)
    except Exception as e:
        import traceback
        probs.append("island_core: " + traceback.format_exc(limit=3).strip().splitlines()[-1] + f" ({e})")
    for rel in ("plans/health.json", "plans/study.json", "island_config.json", "life.json", "island_settings.json"):
        p = home.p(*rel.split("/"))
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f:
                    json.load(f)
            except Exception as e:
                probs.append(f"{rel}: {e}")
    return probs


# ============================================================== talking to the island (its single-instance socket)
def log(*a):
    try:
        with open(os.path.join(HERE, "setup.log"), "a", encoding="utf-8") as f:
            f.write(dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a) + "\n")
    except OSError:
        pass


def island_running():
    from PySide6.QtNetwork import QLocalSocket
    s = QLocalSocket()
    s.connectToServer(APP_ID)
    ok = s.waitForConnected(300)
    if ok:
        s.disconnectFromServer()
    return ok


def ipc(msgs, wait_ms=1500):
    """JSON lines to the running island; True when it answered (an island from before Setup only opens its panel)."""
    from PySide6.QtNetwork import QLocalSocket
    s = QLocalSocket()
    s.connectToServer(APP_ID)
    if not s.waitForConnected(400):
        return False
    s.write("".join(json.dumps(m) + "\n" for m in msgs).encode("utf-8"))
    s.flush()
    s.waitForBytesWritten(1000)
    ok = s.waitForReadyRead(wait_ms)
    s.disconnectFromServer()
    return ok


def pythonw():
    exe = sys.executable
    if os.name == "nt" and os.path.basename(exe).lower() == "python.exe":
        w = os.path.join(os.path.dirname(exe), "pythonw.exe")
        if os.path.exists(w):
            return w
    return exe


# ============================================================== the window
def run(home, test=False):
    from PySide6.QtCore import QFile, QIODevice, QObject, Qt, QTimer, QUrl, Signal, Slot, QProcess
    from PySide6.QtGui import QIcon, QColor
    from PySide6.QtNetwork import QLocalServer, QLocalSocket
    from PySide6.QtWebChannel import QWebChannel
    from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget
    from island_setup_page import PAGE

    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Island Setup")
    if not test:                                           # one Setup at a time: a second one brings the first forward
        s = QLocalSocket()
        s.connectToServer(SETUP_ID)
        if s.waitForConnected(300):
            s.write(b"show")
            s.flush()
            s.waitForBytesWritten(300)
            return 0
        QLocalServer.removeServer(SETUP_ID)
    errors = []

    class Page(QWebEnginePage):
        def javaScriptConsoleMessage(self, level, message, line, source):
            if level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel:
                errors.append(f"{message} (line {line})")
                log("page error:", message, "line", line)

        def acceptNavigationRequest(self, url, typ, main):     # links open in the browser, never inside Setup
            if typ == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
                from PySide6.QtGui import QDesktopServices
                QDesktopServices.openUrl(url)
                return False
            return super().acceptNavigationRequest(url, typ, main)

    class Bridge(QObject):
        reply = Signal(str)
        event = Signal(str)
        later = Signal(str)

        def __init__(self, win):
            super().__init__()
            self.win = win
            self.later.connect(self.reply.emit, Qt.QueuedConnection)

        def running(self):
            return False if test else island_running()

        def answer(self, rid, result):
            self.reply.emit(json.dumps(dict(id=rid, result=result), ensure_ascii=False))

        @Slot(str)
        def call(self, payload):
            try:
                j = json.loads(payload)
            except ValueError:
                return
            rid, fn, args = j.get("id"), j.get("fn"), j.get("args") or []
            try:
                if fn == "data":
                    d = load_all(home)
                    d["running"] = self.running()
                    self.answer(rid, d)
                elif fn == "save":
                    self.answer(rid, self.save(args[0], args[1]))
                elif fn == "geocode":
                    def work(q=str(args[0])[:80]):
                        try:
                            res = geocode(q)
                        except Exception as e:
                            log("geocode:", e)
                            res = dict(error=f"{type(e).__name__}: {e}"[:160])
                        self.later.emit(json.dumps(dict(id=rid, result=res), ensure_ascii=False))
                    threading.Thread(target=work, daemon=True).start()
                elif fn == "finish":
                    self.answer(rid, True)
                    QTimer.singleShot(0, lambda: self.win.finish(str(args[0]) if args else "close"))
                else:
                    self.answer(rid, None)
            except Exception as e:
                log("call", fn, "failed:", repr(e))
                self.answer(rid, dict(ok=False, msg=f"{type(e).__name__}: {e}"))

        def save(self, section, payload):
            if section not in SAVERS:
                return dict(ok=False, msg="unknown step")
            live = self.running()
            r = save_section(home, section, payload, live)
            if not r["ok"]:
                log("save", section, "failed:", r["msg"])
                return r
            self.win.need_restart |= r["restart"]
            if live:
                if not ipc(r["cmds"] + [{"do": "reload"}]) and r["cmds"]:
                    r2 = save_section(home, section, payload, False)      # the island didn't answer: write the files
                    r["files"] += r2["files"]
                    live = False
            r["live"] = live
            log("saved", section, r["files"], "(told the island)" if live and r["cmds"] else "")
            return r

    class Win(QWidget):
        def __init__(self):
            super().__init__()
            self.need_restart, self.done = False, False
            self.setWindowTitle("Island Setup")
            for ico in ("island.ico", "deck-icon.png"):
                if os.path.exists(os.path.join(HERE, ico)):
                    self.setWindowIcon(QIcon(os.path.join(HERE, ico)))
                    break
            self.setStyleSheet("background:#0a0b0f")
            lay = QVBoxLayout(self)
            lay.setContentsMargins(0, 0, 0, 0)
            self.view = QWebEngineView(self)
            self.page = Page(self.view)
            self.view.setPage(self.page)
            self.page.setBackgroundColor(QColor("#0a0b0f"))
            st = self.page.settings()
            st.setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)
            self.view.setContextMenuPolicy(Qt.NoContextMenu)
            lay.addWidget(self.view)
            self.bridge = Bridge(self)
            self.channel = QWebChannel(self.page)
            self.channel.registerObject("bridge", self.bridge)
            self.page.setWebChannel(self.channel)
            self.page.loadFinished.connect(self.loaded)
            self.page.setHtml(PAGE, QUrl.fromLocalFile(os.path.join(HERE, "setup.html")))   # fonts/ resolve next to it
            self.setMinimumSize(760, 540)
            try:                                                # fits small laptop screens (1366x768: under the taskbar)
                from PySide6.QtGui import QGuiApplication
                av = QGuiApplication.primaryScreen().availableGeometry()
                self.resize(min(1040, av.width() - 40), min(720, av.height() - 30))
                self.move(av.left() + (av.width() - self.width()) // 2, av.top() + max(0, (av.height() - self.height() - 30) // 2))
            except Exception:
                self.resize(1040, 720)
            self.server = None
            if not test:
                self.server = QLocalServer(self)
                self.server.listen(SETUP_ID)
                self.server.newConnection.connect(self.poke)
                self.watch = QTimer(self)                       # the island's dot in the corner: started / stopped
                self.watch.timeout.connect(self.island_dot)
                self.watch.start(4000)
                self._live = None

        def island_dot(self):
            live = island_running()
            if live != self._live:
                self._live = live
                self.bridge.event.emit(json.dumps(dict(kind="island", running=live)))

        def poke(self):
            c = self.server.nextPendingConnection()
            if c:
                c.readyRead.connect(lambda: (c.readAll(), self.front()))

        def front(self):
            self.showNormal()
            self.raise_()
            self.activateWindow()

        def loaded(self, ok):
            f = QFile(":/qtwebchannel/qwebchannel.js")         # Windows can't load qrc:// from the page itself
            js = ""
            if f.open(QIODevice.ReadOnly):
                js = bytes(f.readAll()).decode("utf-8", "replace")
                f.close()
            self.page.runJavaScript(js + "\n;window.__connect && window.__connect()")

        def showEvent(self, e):
            super().showEvent(e)
            if os.name == "nt":                                 # dark title bar like the rest of the window
                try:
                    import ctypes
                    v = ctypes.c_int(1)
                    ctypes.windll.dwmapi.DwmSetWindowAttribute(int(self.winId()), 20, ctypes.byref(v), 4)
                except Exception:
                    pass

        def finish(self, action):
            """Done: open the island (restart it if the city changed, start it if it isn't running), then close."""
            if test:
                return
            if island_running():
                if self.need_restart:
                    ipc([{"do": "restart"}])
                elif action == "open":
                    ipc([{"do": "open"}])
            elif action == "open":
                p = os.path.join(home.dir, "island2.py")
                if os.path.exists(p):
                    QProcess.startDetached(pythonw(), [p], home.dir)
            self.need_restart, self.done = False, True
            self.close()

        def closeEvent(self, e):
            if self.need_restart and not test and island_running():
                ipc([{"do": "restart"}])                     # a new city needs a fresh island
            super().closeEvent(e)

    win = Win()
    if test:
        return win, errors
    win.show()
    return app.exec()


# ============================================================== self-tests
def _sample_run(home):
    """Every step with sample answers, straight through the savers. -> list of problems"""
    bad = []

    def ok(c, what):
        if not c:
            bad.append(what)

    d = load_all(home)
    ok(d["template"], "a fresh copy reads as the template")
    ok(d["week"] == [], "the template's example blocks are hidden")
    ok(all("replace me" not in m["text"] for m in d["food"]["meals"]), "placeholder meal text is blanked")
    ok(d["gym"]["on"] is False, "gym starts off on a fresh copy")
    steps = [
        ("place", dict(city=dict(name="Testville", lat=31.951, lon=35.933), method=4, weather=True, prayer=True)),
        ("week", [dict(type="class", title="Physics lecture", where="Room 5", days=["0", "2"], start="10:00", end="11:30", remind=True),
                  dict(type="trip", title="Bus", where="", days=["0", "2"], start="9:00", end="09:45", remind=False),
                  dict(type="work", title="", days=["1"], start="10:00", end="12:00")]),                 # no title: dropped
        ("food", dict(water=dict(goal_l=3.5, every=45, start="08:30", end="23:00"),
                      meals=[dict(id="m1", name="Breakfast", time="09:00", text="Eggs"), dict(name="Snack", time="17:00")],
                      vitamins=[dict(name="Vitamin D", dose="2000 IU", time="10:00")])),
        ("gym", dict(on=True, days=["0", "3"], time="18:30", length=75,
                     sessions=[dict(id="A", name="Push", exercises="Bench press 3x8-10\nSquat  3×6–8\nDips"),
                               dict(id="", name="Pull", exercises="Rows 3x10\nPull-ups 4x6")],
                     walk=dict(on=True, days=["5"], text="Walk 40 min"))),
        ("study", dict(on=True, exam_name="Finals", exam_day=(today() + dt.timedelta(days=50)).isoformat(),
                       subjects=[dict(key="P", name="Physics", hours="2h", lessons="Motion\nForces\nEnergy"),
                                 dict(key="M", name="Calculus", hours="45m", lessons="Limits\nDerivatives")],
                       plan={"0": [dict(key="P", time="17:00")], "2": [dict(key="P", time="19:00"), dict(key="M", time="16:00")],
                             "4": [dict(key="H", time="12:00")]})),                                        # H isn't a subject: dropped
        ("extras", dict(big=dict(title="Trip", date=(today() + dt.timedelta(days=30)).isoformat()))),
    ]
    for name, payload in steps:
        r = save_section(home, name, payload, False)
        ok(r["ok"], f"{name} saves ({r['msg']})")
    h = home.read("plans/health.json", {})
    s = home.read("plans/study.json", {})
    cfg = home.read("island_config.json", {})
    st = home.read("island_settings.json", {})
    life = home.read("life.json", {})
    ok(cfg.get("city") == ["Testville", 31.951, 35.933] and cfg.get("prayer_method") == 4, "city + method in island_config.json")
    ok(st.get("weather") is True, "weather on in island_settings.json")
    ok([b["title"] for b in h["schedule"]] == ["Physics lecture", "Bus"], "week blocks saved in your order, empty one dropped")
    ok(h["schedule"][1]["start"] == "09:00" and h["schedule"][1]["cat"] == "T", "trip block: padded time, trip colour")
    ok(h["schedule"][0].get("remind") is True and not h["schedule"][1].get("remind"), "reminders as picked")
    ok(h["water"]["goal_ml"] == 3500 and h["water"]["remind_every_min"] == 45, "water goal + reminders")
    ok([m["name"] for m in h["meals"]] == ["Breakfast", "Snack"] and h["meals"][0]["id"] == "m1", "meals keep their ids")
    ok(h["vitamins"][0]["name"] == "Vitamin D", "vitamin saved")
    w = h["workouts"]
    ok(w["gym_days"] == ["0", "3"] and w["cycle"] == ["A", "B"] and w["length_min"] == 75, "gym days, rotation, length")
    ex = w["sessions"]["A"]["exercises"]
    ok([(e["name"], e["sets"]) for e in ex] == [("Bench press", "3×8–10"), ("Squat", "3×6–8"), ("Dips", "")], "exercises parsed")
    ok(ex[1]["id"] == "A-1" and ex[1]["rir"] == "1–2", "an exercise kept from the template keeps its id and RIR")
    ok(w["walk"]["days"] == ["5"] and w["walk"]["text"] == "Walk 40 min", "walk saved")
    ok(h.get("updated_by") == "Island Setup" and "log" in h and "categories" in h, "plan stamped, other keys kept")
    ok(list(s["subjects"]) == ["P", "M"] and [i["id"] for i in s["subjects"]["P"]["items"]] == ["P01", "P02", "P03"], "lessons with ids")
    ok(s["rhythm"]["content"] == {"0": ["P"], "2": ["M", "P"]} and s["times"]["2"] == ["16:00", "19:00"], "study week in time order")
    ok(s["hours"] == {"P": "2h", "M": "45m"}, "session lengths")
    ok(life.get("big", {}).get("title") == "Trip", "big countdown in life.json")
    # run it again with edits: done lessons keep their date, reordered lessons keep their ids
    s["subjects"]["P"]["items"][1]["done"] = today().isoformat()
    home.write("plans/study.json", s)
    r = save_section(home, "study", dict(on=True, exam_name="Finals", exam_day=s["exam_day"],
                                         subjects=[dict(key="P", name="Physics", hours="2h", lessons="Forces\nMotion\nWaves\nEnergy"),
                                                   dict(key="M", name="Calculus", hours="45m", lessons="Limits\nDerivatives")],
                                         plan={"0": [dict(key="P", time="17:00")]}), False)
    s2 = home.read("plans/study.json", {})
    items = {i["text"]: i for i in s2["subjects"]["P"]["items"]}
    ok(r["ok"] and items["Forces"]["id"] == "P02" and items["Forces"]["done"] == today().isoformat(), "a done lesson stays done")
    ok(items["Waves"]["id"] == "P04" and items["Motion"]["id"] == "P01", "a new lesson gets a new id")
    d2 = load_all(home)
    ok(d2["template"] is False and d2["gym"]["on"] and d2["study"]["on"], "second run starts from what's there")
    ok(d2["week"][0]["title"] == "Physics lecture" and d2["week"][0]["type"] == "class", "week reads back")
    hh = home.read("plans/health.json", {})
    hh["schedule"].append(dict(id="care-1", kind="care", cat="V", title="Skin care", days=["0"], start="22:00", end="22:15"))
    home.write("plans/health.json", hh)
    d3 = load_all(home)
    ok(d3["week"][-1]["remind"] is False, "a block without 'remind' reads as off (like the island)")
    save_section(home, "week", d3["week"], False)
    last = home.read("plans/health.json", {})["schedule"][-1]
    ok(last["kind"] == "care" and last["cat"] == "V" and "setup_type" not in last, "a hand-made block keeps its own kind and colour")
    ok(d2["study"]["subjects"][0]["done"] == ["Forces"], "done lessons read back")
    r = save_section(home, "gym", d2["gym"], False)
    ok(r["ok"] and home.read("plans/health.json", {})["workouts"]["sessions"]["A"]["exercises"] == ex, "saving unchanged gym changes nothing")
    pf = load_all(home)["perf"]
    ok(pf["mode"] == "auto" and all(pf["on"].values()), "speed & RAM: a fresh copy has everything on")
    r = save_section(home, "speed", dict(mode="lite", on=dict(pf["on"], desk=False, look=False)), False)
    sv = home.read("island_settings.json", {})
    ok(r["ok"] and sv.get("ram_mode") == "lite" and sv.get("desk") is False and sv.get("motion") == "calm" and "viz" not in sv,
       "speed & RAM: lite + only what was switched off")
    pf = load_all(home)["perf"]
    ok(pf["mode"] == "lite" and not pf["on"]["desk"] and not pf["on"]["look"] and pf["on"]["lyrics"], "speed & RAM reads back")
    r = save_section(home, "speed", pf, False)
    ok(r["ok"] and r["files"] == [], "unchanged speed & RAM writes nothing")
    r = save_section(home, "speed", dict(pf, edition="tery"), False)
    sv = home.read("island_settings.json", {})
    ok(r["ok"] and sv.get("profile") == "tery" and sv.get("prayer") is False and sv.get("ram_mode") == "lite", "Tery: no planner settings")
    ok(load_all(home)["perf"]["edition"] == "tery", "Tery reads back")
    r = save_section(home, "speed", dict(load_all(home)["perf"], edition="full"), False)
    sv = home.read("island_settings.json", {})
    ok(r["ok"] and sv.get("profile") == "full" and sv.get("prayer") is True, "back to Everything")
    r = save_section(home, "extras", dict(big=dict(title="", date="")), False)
    ok("big" not in home.read("life.json", {}), "countdown can be cleared")
    ok(os.path.isdir(home.p("backups", f"setup-{home.stamp}", "plans")), "backups made before changing files")
    bad += verify(home)
    return bad


def selftest(ui):
    import tempfile
    tmp = tempfile.mkdtemp(prefix="island-setup-test-")
    for rel in ("plans/health.json", "plans/study.json"):
        os.makedirs(os.path.join(tmp, "plans"), exist_ok=True)
        shutil.copy2(os.path.join(HERE, *rel.split("/")), os.path.join(tmp, *rel.split("/")))
    home = Home(tmp)
    bad = _sample_run(home)
    print(("data: ok" if not bad else "data: FAILED\n  - " + "\n  - ".join(bad)), flush=True)
    if ui:
        tmp2 = tempfile.mkdtemp(prefix="island-setup-ui-")
        for rel in ("plans/health.json", "plans/study.json"):
            os.makedirs(os.path.join(tmp2, "plans"), exist_ok=True)
            shutil.copy2(os.path.join(HERE, *rel.split("/")), os.path.join(tmp2, *rel.split("/")))
        bad_ui = _ui_test(Home(tmp2))
        print(("page: ok" if not bad_ui else "page: FAILED\n  - " + "\n  - ".join(bad_ui)), flush=True)
        bad += bad_ui
        shutil.rmtree(tmp2, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return 1 if bad else 0


def _ui_test(home):
    """Loads the real page offscreen and lets it walk every step itself (window.__selftest) through the real bridge."""
    if os.name != "nt":                      # Linux CI / no screen; on Windows the window really opens
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "") + " --disable-gpu --no-sandbox"
    from PySide6.QtCore import QTimer, QEventLoop
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    win, errors = run(home, test=True)
    win.show()
    res = {}
    loop = QEventLoop()
    t0 = dt.datetime.now()

    def poll():
        if (dt.datetime.now() - t0).total_seconds() > 90:
            res["r"] = json.dumps(dict(ok=False, err="timed out (page never finished)"))
            return loop.quit()

        def got(v):
            if v:
                res["r"] = v
                loop.quit()
            elif v is None or v == "":
                QTimer.singleShot(400, poll)
        win.page.runJavaScript("(function(){if(typeof S==='undefined'||!S||!py)return '';if(!window.__st){window.__st='…';__selftest().then(r=>window.__st=r)}"
                               "return window.__st==='…'?'':window.__st})()", 0, got)
    QTimer.singleShot(800, poll)
    loop.exec()
    r = json.loads(res.get("r") or "{}")
    bad = [] if r.get("ok") else [f"page walk: {r.get('err')} (done: {r.get('log')})"]
    bad += [f"page error: {e}" for e in errors]
    h = home.read("plans/health.json", {})
    if not any(b.get("title") == "Physics lecture" for b in h.get("schedule", [])):
        bad.append("the page's week didn't reach health.json")
    if home.read("plans/study.json", {}).get("subjects", {}).get("M", {}).get("name") != "Calculus":
        bad.append("the page's study plan didn't reach study.json")
    bad += verify(home)
    win.close()
    return bad


if __name__ == "__main__":
    args = sys.argv[1:]
    home = Home(args[args.index("--home") + 1] if "--home" in args else HERE)
    if "--selftest" in args or "--selftest-ui" in args:
        sys.exit(selftest("--selftest-ui" in args))
    if "--dump-page" in args:
        from island_setup_page import PAGE
        with open(args[args.index("--dump-page") + 1], "w", encoding="utf-8") as f:
            f.write(PAGE)
        sys.exit(0)
    sys.exit(run(home))
