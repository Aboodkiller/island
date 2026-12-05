"""
island_feats.py - settings + housekeeping for the island (no Qt in here).

  Settings      island_settings.json: every feature toggle; SCHEMA drives the panel's Settings tab
  housekeep()   weekly backup of configs/plans into backups/, old *.bak-* files moved to _to_delete/baks
  trim_memory() hands the island's unused RAM (incl. the web view processes) back to Windows
  heartbeat()   tells island_watchdog.pyw the UI thread is alive

Nothing here deletes files: old things are MOVED into _to_delete\\ (the user empties it himself).
"""

import datetime as dt
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(HERE, "island_settings.json")
HEARTBEAT = os.path.join(HERE, "heartbeat.txt")
BACKUPS = os.path.join(HERE, "backups")
TRASH = os.path.join(HERE, "_to_delete")

# --------------------------------------------------------------------------- settings schema
# type: bool | choice (opts = [[value, label], ...]) | button (runs on_action "do" <k>)
# "state": True = lives in island_state.json (handled by the host), not in island_settings.json
SCHEMA = [
    dict(id="look", t="Look", items=[
        dict(k="theme", t="Theme", type="choice",
             opts=[["default", "Night"], ["berserk", "Berserk"], ["qawi", "QAWI"], ["album", "Album"]]),
        dict(k="pillstyle", t="Pill", type="choice", opts=[["clean", "Clean"], ["classic", "Classic"]]),
        dict(k="shape", t="Shape", type="choice", opts=[["notch", "Notch"], ["float", "Floating"]]),
        dict(k="rim", t="Music glow rim", type="bool"),
        dict(k="weather", t="Weather", d="the forecast in the island and its widgets (off: nothing is fetched)", type="bool"),
        dict(k="desk", t="Desktop widgets", d="on the wallpaper, under your windows · hover them to edit", type="bool"),
        dict(k="buddy", t="Island buddy", type="choice", opts=[["orb", "Orb"], ["bars", "Pulse bars"], ["ring", "Ring"], ["dots", "Dot grid"], ["off", "Off"]]),
        dict(k="split", t="Timer bubble", type="bool"),
        dict(k="scale", t="Size", type="choice",
             opts=[[0.8, "80"], [0.9, "90"], [1.0, "100"], [1.1, "110"], [1.2, "120"], [1.3, "130"]]),
        dict(k="motion", t="Motion", type="choice", opts=[["calm", "Calm"], ["springy", "Springy"], ["extra", "Extra"]]),
        dict(k="font", t="Font", type="choice", opts=[["geist", "Geist"], ["segoe", "Segoe"]]),
        dict(k="icons", t="Icons", type="bool"),
        dict(k="digits", t="Rolling numbers", type="bool"),
        dict(k="glow", t="Edge glow near the mouse", type="bool"),
        dict(k="accent", t="Colored edge", type="bool"),
        dict(k="bump", t="Bump on new events", type="bool"),
        dict(k="breathe", t="Breathing edge", type="bool"),
        dict(k="heatmap", t="12-week heatmap", type="bool"),
    ]),
    dict(id="music", t="Music", items=[
        dict(k="viz", t="Live music bars", type="bool"),
        dict(k="lyrics", t="Lyrics", type="choice", opts=[["off", "Off"], ["peek", "Card"], ["pill", "Card + pill"]]),
        dict(k="squig", t="Squiggly song bar", type="bool"),
        dict(k="player", t="Player", type="choice", opts=[["pill", "Pill"], ["full", "Big"]]),
        dict(k="artbg", t="Album art backdrop", type="bool"),
    ]),
    dict(id="sounds", t="Sounds", items=[
        dict(k="sounds", t="Sounds", type="choice", opts=[["soft", "Soft"], ["custom", "Your file"], ["windows", "Windows"], ["off", "Off"]]),
        dict(k="sound_folder", t="Your sound files", d="Drop notify.mp3 (or .wav) in this folder, then pick Your file", type="button", label="Open"),
        dict(k="sound_vol", t="Volume", type="choice", opts=[[0.35, "Low"], [0.65, "Mid"], [1.0, "High"]]),
        dict(k="confetti", t="Celebrate 100% days", type="bool"),
        dict(k="test_sounds", t="Preview sounds", type="button", label="Play"),
        dict(k="test_confetti", t="Preview celebration", type="button", label="Play"),
    ]),
    dict(id="day", t="Day", items=[
        dict(k="prayer", t="Prayer times + adhan", d="Amman (Awqaf times). prayer.mp3 in your sounds folder = a real adhan", type="bool"),
        dict(k="adhkar", t="Morning and evening adhkar", type="bool"),
        dict(k="brief", t="Morning briefing", d="Your day + your sleep, when you sit down", type="bool"),
        dict(k="recap", t="Night recap", d="Around 10:45 PM", type="bool"),
        dict(k="bedtime", t="Bedtime", type="choice", opts=[["23:30", "11:30"], ["00:00", "12:00"], ["00:30", "12:30"], ["01:00", "1:00"], ["off", "Off"]]),
        dict(k="stretch", t="Stand-up nudge", d="After an hour at the PC, not during focus", type="bool"),
        dict(k="checkin", t="Sunday check-in reminder", d="QAWIFit weekly check-in", type="bool"),
    ]),
    dict(id="notify", t="Notifications", items=[
        dict(k="mirror_whatsapp", t="Show WhatsApp messages", type="bool"),
        dict(k="mirror_phone", t="Show iPhone notifications (Phone Link)", type="bool"),
        dict(k="mirror_discord", t="Show Discord", type="bool"),
        dict(k="mirror_outlook", t="Show Outlook", type="bool"),
        dict(k="quiet", t="Quiet hours", d="No toasts (prayer + timers still come). Missed ones wait in the bell tab", type="choice",
             opts=[["off", "Off"], ["23:30-07:30", "11:30–7:30"], ["00:30-08:00", "12:30–8"], ["01:00-09:00", "1–9"]]),
        dict(k="wx_alerts", t="Rain and dust alerts", type="bool"),
        dict(k="screen", t="Screen time", d="Per app, per day. Never leaves this PC", type="bool"),
    ]),
    dict(id="voice", t="Voice", items=[
        dict(k="voice", t="Voice assistant", d="Hold the key, talk, let go. It runs on this PC: nothing is sent online", type="bool"),
        dict(k="voice_key", t="Hold to talk", type="choice", opts=[["rctrl", "Right Ctrl"], ["ralt", "Right Alt"], ["x1", "Mouse back"], ["x2", "Mouse fwd"]]),
        dict(k="wake", t='Say "Hey Island"', d="Listens only for that phrase. Sleeps while a game is in front", type="bool"),
        dict(k="voice_model", t="Speech model", type="choice", opts=[["base", "Fast"], ["small", "Accurate"]]),
        dict(k="voice_install", t="Install voice", d="One time, about 250 MB (speech-to-text that runs on this PC). The model downloads on first use", type="button", label="Install"),
        dict(k="brain", t="AI brain", d="For anything the island doesn't know: a small model on this PC works out the command or answers. Offline",
             type="choice", opts=[["off", "Off"], ["fast", "Fast"], ["smart", "Smart"]]),
        dict(k="brain_install", t="Set up the brain", d="Ollama + Qwen 3.5, about 4 GB, one time", type="button", label="Install"),
        dict(k="say_voices", t="Pronunciation voices", d="Windows' Mandarin + German voices for the speaker on the word of the day", type="button", label="Add voices"),
    ]),
    dict(id="study", t="Study", items=[
        dict(k="guard", t="Distraction guard", d="A game in front during focus time: the island calls you out", type="bool"),
        dict(k="next_nudge", t="Next one's ready", d="Finish a study block early: the island offers the next session right away", type="bool"),
        dict(k="block", t="Block YouTube, Instagram, TikTok", d="During study blocks + focus sessions. Needs the setup below once", type="bool"),
        dict(k="block_setup", t="Site blocker setup", d="One time. Windows asks for admin", type="button", label="Set up"),
    ]),
    dict(id="windows", t="Windows", items=[
        dict(k="volhud", t="Volume HUD", d="Volume keys show here, not Windows' box", type="bool"),
        dict(k="locks", t="Caps / Num lock", type="bool"),
        dict(k="lang", t="Keyboard language", type="bool"),
        dict(k="privacy_dots", t="Mic & camera dots", type="bool"),
        dict(k="battery", t="Charging & low battery", type="bool"),
        dict(k="devbat", t="Mouse & keyboard battery", d="2.4 GHz dongles (Attack Shark, VIA keyboards) · Widgets tab", type="bool"),
        dict(k="shots", t="Screenshot preview", type="bool"),
        dict(k="downloads", t="Finished downloads", type="bool"),
        dict(k="clips", t="Clipboard history", d="Win+Alt+Space, type clip", type="bool"),
        dict(k="net", t="Offline alert", type="bool"),
        dict(k="share", t="Private while OBS runs", type="bool"),
    ]),
    dict(id="dev", t="Dev", items=[
        dict(k="mcp_setup", t="Island for Claude Desktop (MCP)", d="Copies the config to paste into claude_desktop_config.json", type="button", label="Copy"),
        dict(k="lan", t="Phone & tablet deck", d="Music, volume per app, mic and your buttons from the phone or tablet. If Windows asks: Private networks", type="bool"),
        dict(k="deck_qr", t="Scan with the phone / tablet camera", d="iPhone: Share > Add to Home Screen. Android: menu > Install app. Same home network as the PC", type="qr"),
        dict(k="lan_copy", t="Deck link", d="Has its key in it, so don't post it anywhere", type="button", label="Copy"),
        dict(k="deck_usb", t="Tablet over USB (Android)", d="USB debugging on + adb on the PC. Opens on the tablet by itself", type="bool"),
    ]),
    dict(id="island", t="Island", items=[
        dict(k="auto_update", t="Update by itself", d="Checks GitHub every few hours. Only the island's code changes, never your plans or settings", type="bool", shared=True),
        dict(k="update_now", t="Check for updates", type="button", label="Check", shared=True),
        dict(k="profile", t="Edition", d="Tery = just the music player, a clock and timers: no planner, no reminders",
             type="choice", opts=[["full", "Everything"], ["tery", "Tery"]]),
        dict(k="dev", t="Dev mode", d="Every setting, the System tab and the tools. Off = one simple page", type="bool"),
        dict(k="simple", t="Simple mode", d="Only the basics: fewer tabs, settings and pop-ups. Off = everything", type="bool"),
        dict(k="welcomed", t="Welcome card seen", type="bool", hidden=True),
        dict(k="compact", t="Compact island", type="bool", state=True),
        dict(k="follow", t="Follow the mouse to other screens", type="bool"),
        dict(k="autohide", t="Auto-hide the pill", d="Folds into a thin line; touch the top edge to bring it back", type="bool"),
        dict(k="watchdog", t="Auto-restart if it crashes", type="bool"),
        dict(k="live_reload", t="Live-reload the look", type="bool"),
        dict(k="update_toast", t="Update toasts", type="bool"),
        dict(k="ram_mode", t="Memory", d="Lite = for 8–16 GB laptops: smaller page limits, no pre-loaded player, lighter "
             "web engine. Restart the island after changing it", type="choice", opts=[["auto", "Auto"], ["lite", "Lite"], ["full", "Full"]]),
        dict(k="ram_trim", t="Trim RAM when idle", type="bool"),
        dict(k="backups", t="Weekly backup", type="bool"),
        dict(k="restart", t="Restart island", type="button", label="Restart"),
        dict(k="folder", t="Island folder", type="button", label="Open"),
        dict(k="log", t="Log", type="button", label="Open"),
    ]),
]

DEFAULTS = dict(profile="full", ram_mode="auto", dev=False, simple=True, welcomed=False, auto_update=True, shape="notch", rim=True, pet=True, buddy="orb", desk=True, weather=False, split=True, devbat=True, squig=True, voice=False, voice_key="rctrl", wake=True, voice_model="base", brain="off", lan=False, deck_usb=False, checkin=False, mirror_whatsapp=True, mirror_phone=True, mirror_discord=False, mirror_outlook=False, quiet="off", wx_alerts=True, screen=True, prayer=True, adhkar=False, brief=True, recap=False, bedtime="00:00", stretch=False, block=False, guard=True, next_nudge=True, autohide=False, player="pill", follow=True, watchdog=True, live_reload=True, update_toast=True, ram_trim=True, backups=True,
                theme="default", pillstyle="clean", font="geist", scale=1.0, motion="springy", icons=True, digits=True, glow=True,
                accent=True, bump=True, breathe=False, heatmap=True, glass=False,
                viz=True, lyrics="pill", artbg=True, sounds="soft", sound_vol=0.65, confetti=True,
                volhud=True, locks=True, lang=True, privacy_dots=True, battery=True, shots=True, downloads=True,
                clips=True, net=True, share=True)


def schema_item(k):
    for g in SCHEMA:
        for it in g["items"]:
            if it["k"] == k:
                return it
    return None


# ---------------------------------------------------------------------------- r74: lighter islands
# Chromium switches for ram_mode "lite": Chromium's low-end-device memory mode, and every page of the island shares one
# page process (desktop widgets, pop-out player) instead of one each. (Qt splits these on spaces: no spaces inside one.)
LITE_FLAGS = "--enable-low-end-device-mode --renderer-process-limit=1"

# RAM in MB (private memory: the island + its web engine processes), "about" after a few hours of normal use.
# Two sources: installer/measure.py on a clean 16 GB Windows PC (fresh start: island 140, each page 30-60, desktop widgets
# +55 in their own page process vs +12 sharing Lite's one, the pre-loaded player +32, the small features ~4 together),
# and an island running all day on a real PC (each page grows to 250-500 while music, lyrics and covers come and go;
# Python side ~200 without QAWIFit/brain). Pages grow until the island resets them: Lite at 0.9 GB, Auto/16 GB at 1.5.
# BASE = the island itself in each memory mode (Full = + the music player kept loaded for an instant pop-out).
BASE_MB = dict(lite=450, auto=550, full=800)
# Every feature the installer and Island Setup list, with its RAM. on/off = the settings behind it.
FEATURES = [
    dict(id="desk", t="Desktop widgets", d="clock, weather and music on your wallpaper", mb=250, mb_lite=100,
         on=dict(desk=True), off=dict(desk=False)),
    dict(id="viz", t="Live music bars", d="bars that move with your music", mb=25, on=dict(viz=True), off=dict(viz=False)),
    dict(id="artbg", t="Album cover backdrop", d="the song's cover, blurred behind the island", mb=25,
         on=dict(artbg=True), off=dict(artbg=False)),
    dict(id="lyrics", t="Lyrics", d="synced lyrics for the song that's playing", mb=15, on=dict(lyrics="pill"), off=dict(lyrics="off")),
    dict(id="look", t="Animations and glow", d="springy motion, rolling numbers, mouse glow", mb=10,
         on=dict(motion="springy", glow=True, digits=True, rim=True, squig=True),
         off=dict(motion="calm", glow=False, breathe=False, digits=False, rim=False, squig=False)),
    dict(id="buddy", t="Island buddy", d="the little orb that reacts to you", mb=5, on=dict(buddy="orb"), off=dict(buddy="off")),
    dict(id="screen", t="Screen time", d="time per app, per day (never leaves the PC)", mb=5, on=dict(screen=True), off=dict(screen=False)),
    dict(id="clips", t="Clipboard history", d="what you copied, searchable", mb=5, on=dict(clips=True), off=dict(clips=False)),
    dict(id="devbat", t="Mouse and keyboard battery", d="2.4 GHz dongles", mb=5, on=dict(devbat=True), off=dict(devbat=False)),
    dict(id="heatmap", t="12-week heatmap", d="your streak, day by day", mb=2, on=dict(heatmap=True), off=dict(heatmap=False)),
]
# Lite only drops the heavy things; everything small stays on.
PRESETS = dict(lite=("lite", dict(desk=False)), balanced=("auto", {}), full=("full", {}))
LITE = dict(ram_mode="lite", desk=False)


def feature_on(vals, f):
    """Is this feature on in these settings? (on = any of its settings differs from its off value)"""
    return any(vals.get(k, DEFAULTS.get(k)) != v for k, v in f["off"].items())


def ram_estimate(mode, on):
    """MB for a ram_mode (auto/lite/full) + {feature id: on} (the same sum the installer page does)."""
    m = mode if mode in BASE_MB else "auto"
    return BASE_MB[m] + sum((f.get("mb_lite", f["mb"]) if m == "lite" else f["mb"]) for f in FEATURES if on.get(f["id"]))


def iss_code():
    """Pascal for the installer's "How light?" page (installer/features.iss, made by build.ps1 from FEATURES)."""
    q = lambda t: "'" + str(t).replace("'", "''") + "'"
    js = lambda d: ", ".join(json.dumps(k) + ": " + json.dumps(v) for k, v in d.items())
    out = ["{ made by installer/build.ps1 from island_feats.FEATURES: don't edit by hand }",
           f"#define W_base_lite {BASE_MB['lite']}", f"#define W_base_auto {BASE_MB['auto']}", f"#define W_base_full {BASE_MB['full']}",
           f"#define FEAT_N {len(FEATURES)}", f"#define FEAT_DESK {[f['id'] for f in FEATURES].index('desk')}",
           "", "procedure AddFeatures(L: TNewCheckListBox);", "begin"]
    for f in FEATURES:
        out.append(f"  L.AddCheckBox({q(f['t'] + ': ' + f['d'])}, {q('+' + str(f['mb']) + ' MB')}, 0, True, True, False, False, nil);")
    out += ["end;", "", "function FeatMB(I: Integer; Lite: Boolean): Integer;", "begin", "  Result := 0;", "  case I of"]
    for i, f in enumerate(FEATURES):
        out.append(f"    {i}: if Lite then Result := {f.get('mb_lite', f['mb'])} else Result := {f['mb']};")
    out += ["  end;", "end;", "", "function FeatJson(I: Integer; IsOn: Boolean): String;", "begin", "  Result := '';", "  case I of"]
    for i, f in enumerate(FEATURES):
        out.append(f"    {i}: if IsOn then Result := {q(js(f['on']))} else Result := {q(js(f['off']))};")
    out += ["  end;", "end;", "", "function TeryJson(): String;", "begin",
            f"  Result := {q(js({k: v for k, v in TERY.items() if k != 'profile'}))};", "end;", ""]
    return "\n".join(out)


# Settings Island Setup may change on a running island (over its socket)
# r76: the Tery edition: the player, a clock, timers and the dashboard. Everything that plans or reminds is off.
TERY = dict(profile="tery", prayer=False, adhkar=False, brief=False, recap=False, bedtime="off", stretch=False,
            checkin=False, guard=False, next_nudge=False, block=False, heatmap=False, welcomed=True)
FULL_BACK = dict({k: DEFAULTS[k] for k in TERY if k != "profile"}, profile="full")      # back to Everything


def tery_plans():
    """Tery has no planner: a fresh copy's example plans are emptied so nothing from them shows or reminds."""
    p = os.path.join(HERE, "plans", "health.json")
    try:
        with open(p, encoding="utf-8") as f:
            h = json.load(f)
    except Exception:
        return False
    if str(h.get("updated_by", "")).strip().lower() != "template":
        return False
    h.update(schedule=[], meals=[], vitamins=[], updated_by="Tery (no planner)")
    wo = h.setdefault("workouts", {})
    wo.update(gym_days=[], optional_days=[])
    wo.pop("walk", None)
    h.setdefault("water", {})["goal_ml"] = 0
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(h, f, ensure_ascii=False, indent=2)
    os.replace(tmp, p)
    print("tery: example plans emptied")
    return True


SETUP_KEYS = {"weather", "prayer", "ram_mode"} | set(TERY) | {k for f in FEATURES for k in f["on"]} | {k for f in FEATURES for k in f["off"]}


def apply_install_choices():
    """install_choices.json (written by the installer: Lite / Balanced / Full + the boxes ticked) goes into
    island_settings.json once, then moves to backups/ (kept, never deleted)."""
    src = os.path.join(HERE, "install_choices.json")
    if not os.path.exists(src):
        return None
    try:
        with open(src, encoding="utf-8-sig") as f:
            ch = json.load(f)
        if not isinstance(ch, dict):
            raise ValueError("not an object")
        vals = {}
        try:
            with open(SETTINGS_FILE, encoding="utf-8") as f:
                vals = json.load(f)
        except FileNotFoundError:
            pass
        vals.update({k: v for k, v in ch.items() if k in DEFAULTS or k == "ram_mode"})
        tmp = SETTINGS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(vals, f, indent=1)
        os.replace(tmp, SETTINGS_FILE)
        print("settings: installer choices applied:", ", ".join(f"{k}={v}" for k, v in ch.items()))
        if vals.get("profile") == "tery":
            tery_plans()
    except Exception as e:
        print("settings: install_choices.json:", e)
        ch = None
    try:
        os.makedirs(BACKUPS, exist_ok=True)
        shutil.move(src, os.path.join(BACKUPS, f"install_choices-{dt.datetime.now():%Y%m%d-%H%M%S}.json"))
    except OSError as e:
        print("settings: could not move install_choices.json:", e)
    return ch


def load_settings():
    """Defaults merged with island_settings.json (unknown keys are kept, so newer files still load)."""
    vals = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            j = json.load(f)
        if isinstance(j, dict):
            vals.update(j)
    except FileNotFoundError:
        pass
    except Exception as e:
        print("settings: could not read island_settings.json:", e)
    return vals


class Settings:
    def __init__(self):
        self.values = load_settings()
        if self.values.get("lyrics") == "on":
            self.values["lyrics"] = "pill"
        self.values["glass"] = False                           # glass removed 3 Nov (broke the island)

    def get(self, k, default=None):
        return self.values.get(k, DEFAULTS.get(k, default))

    def set(self, k, v):
        """Validate against the schema, store, save. Returns True if the value changed."""
        it = schema_item(k)
        if it is None or it.get("state") or it["type"] == "button":
            return False
        if it["type"] == "bool":
            v = bool(v)
        elif it["type"] == "choice":
            if v not in [o[0] for o in it["opts"]]:
                return False
        if self.values.get(k) == v:
            return False
        self.values[k] = v
        self.save()
        return True

    def save(self):
        try:
            tmp = SETTINGS_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.values, f, indent=1, ensure_ascii=False)
            os.replace(tmp, SETTINGS_FILE)
        except Exception as e:
            print("settings save failed:", e)


# --------------------------------------------------------------------------- heartbeat (for the watchdog)
def heartbeat():
    try:
        with open(HEARTBEAT, "w", encoding="utf-8") as f:
            f.write(f"{time.time():.0f}")
    except Exception:
        pass


def under_watchdog():
    return os.environ.get("ISLAND_WATCHDOG") == "1"


# --------------------------------------------------------------------------- housekeeping
BACKUP_FILES = [  # (source, name in the backup)   firebase-key.json is never copied
    ("island_config.json", "island_config.json"), ("island_state.json", "island_state.json"),
    ("island_settings.json", "island_settings.json"), ("inbox_ledger.json", "inbox_ledger.json"),
    ("qawi_foods_user.json", "qawi_foods_user.json"),
    (os.path.join("plans", "study.json"), "study_plan.json"),
    (os.path.join("plans", "health.json"), "health_plan.json"),
]


def _move_to_trash(path, sub):
    dest_dir = os.path.join(TRASH, sub)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, os.path.basename(path))
    if os.path.exists(dest):
        stem, ext = os.path.splitext(dest)
        dest = f"{stem}-{int(time.time())}{ext}"
    shutil.move(path, dest)


def weekly_backup(keep=8):
    os.makedirs(BACKUPS, exist_ok=True)
    days = sorted(d for d in os.listdir(BACKUPS) if os.path.isdir(os.path.join(BACKUPS, d)))
    today = dt.date.today()
    if days:
        try:
            last = dt.date.fromisoformat(days[-1][:10])
            if (today - last).days < 7:
                return None
        except ValueError:
            pass
    out = os.path.join(BACKUPS, today.isoformat())
    os.makedirs(out, exist_ok=True)
    n = 0
    for src, name in BACKUP_FILES:
        p = os.path.normpath(os.path.join(HERE, src))
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(out, name))
            n += 1
    days = sorted(d for d in os.listdir(BACKUPS) if os.path.isdir(os.path.join(BACKUPS, d)))
    for old in days[:-keep]:
        _move_to_trash(os.path.join(BACKUPS, old), "backups")
    print(f"housekeeping: weekly backup -> backups\\{today.isoformat()} ({n} files)")
    return out


def tidy_baks(days=30):
    """Move *.bak-* files older than `days` into _to_delete\\baks (never deletes)."""
    cut = time.time() - days * 86400
    moved = 0
    for name in os.listdir(HERE):
        p = os.path.join(HERE, name)
        if ".bak" in name and os.path.isfile(p) and os.path.getmtime(p) < cut:
            try:
                _move_to_trash(p, "baks")
                moved += 1
            except Exception as e:
                print("housekeeping: could not move", name, e)
    if moved:
        print(f"housekeeping: moved {moved} old .bak files to _to_delete\\baks")
    return moved


def housekeep(settings):
    try:
        if settings.get("backups"):
            weekly_backup()
        tidy_baks()
    except Exception as e:
        print("housekeeping:", e)


# --------------------------------------------------------------------------- memory trim (Windows)
def _own_child(p):
    try:
        return p.name().lower().startswith("qtwebengineprocess")
    except Exception:
        return False


def trim_memory():
    """EmptyWorkingSet on this process and its children (QtWebEngineProcess). Windows pages it back in
    when needed; Task Manager shows the real, smaller footprint while the island sits idle."""
    if sys.platform != "win32":
        return 0
    try:
        import ctypes
        import psutil
        k32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
        k32.OpenProcess.restype = ctypes.c_void_p
        me = psutil.Process()
        # only the island itself + its web renderer/GPU processes: apps it launched (Ollama keeps the brain's model
        # in RAM, opened apps, ...) are its children too, and emptying their working set just pages them out
        pids = [me.pid] + [c.pid for c in me.children(recursive=True) if _own_child(c)]
        freed, top = 0, ("", 0)
        for pid in pids:
            try:
                before = psutil.Process(pid).memory_info().rss
            except Exception:
                before = 0
            h = k32.OpenProcess(0x0100 | 0x0400, False, pid)     # SET_QUOTA | QUERY_INFORMATION
            if not h:
                continue
            try:
                psapi.EmptyWorkingSet(ctypes.c_void_p(h))
            finally:
                k32.CloseHandle(ctypes.c_void_p(h))
            try:
                got = max(0, before - psutil.Process(pid).memory_info().rss)
                freed += got
                if got > top[1]:
                    top = ("island" if pid == me.pid else psutil.Process(pid).name().replace(".exe", ""), got)
            except Exception:
                pass
        trim_memory.top = top          # the process that gave back the most (for the log line)
        return freed
    except Exception as e:
        print("ram trim:", e)
        return 0
