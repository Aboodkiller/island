# Island

A Dynamic-Island-style widget for Windows: your day plan, study blocks, gym, water, music player with live lyrics,
volume/brightness, timers, notifications, desktop widgets and a phone remote, all in one pill at the top of the screen.

## Install (Windows 10/11)
1. Download **[Island-Setup.exe](https://github.com/Aboodkiller/island/releases/download/beta/Island-Setup.exe)** and run it.
   Stuck or crawling ("4 days left")? GitHub sometimes hands out a slow server: cancel it and click the link again
   (it usually comes in fast the second time), or use a download manager.
2. Windows may say *"Windows protected your PC"*: click **More info**, then **Run anyway** (the installer isn't code-signed).
3. Click through: Next, Install, Finish. No admin rights, and no Python or anything else to install first: it brings its own.
4. **Which Island?** **Everything** is the full thing. **Tery** is just the player, a big clock, timers and the
   dashboard: no planner, no reminders, no prayer or study stuff.
5. **How light?** The installer lists everything Island can do with the RAM each thing adds. **Lite** (picked by itself on
   8–16 GB laptops) uses about 0.5 GB: a lighter engine and no desktop widgets, everything small stays on.
   **Balanced** is about 0.9 GB, **Full** about 1.1 GB. Untick anything you don't want; change it later in Island Setup.

Island starts at the top of your screen and opens **Island Setup** the first time (Tery skips it).

## Island for Mac (beta)

For **Apple silicon Macs (M1 and newer), macOS 14+**. Built like Boring Notch (it lives in the notch, above the menu bar,
on every Space and over fullscreen apps) with everything Island does.

1. Download **[Island.dmg](https://github.com/Aboodkiller/island/releases/download/mac-beta/Island.dmg)** (~170 MB),
   open it and drag **Island** into **Applications**.
2. The first time, macOS says it can't check the app (it isn't notarized yet): open **System Settings → Privacy &
   Security**, scroll down, click **Open Anyway**. Only once.
3. Island sits **in the notch**. On a MacBook with a notch it wraps around the camera; on other Macs it's a small pill at
   the top.
   - **Hover** the notch: the quick view (music, what's next, timers, shelf, mirror). **Click**: the full island.
   - **Two-finger swipe down** on it opens it, **up** closes it; **sideways** skips songs.
   - **⌥Space**: the command bar. The menu-bar icon has Settings, the dashboard, open at login and more.
   - Volume keys show in the notch. Drop files on it to keep them on the shelf (AirDrop button included).

Now playing works with every player (Spotify, Music, browsers, ...). Intel Mac? Run it from source:
`pip install -r requirements-mac.txt && python island2.py`.

## Make it yours: Island Setup
A small window with a few questions, about three minutes, no AI needed:

| Step | What you tell it |
|---|---|
| Your city | for prayer times and the weather (search by name, or type the coordinates) |
| Your week | classes, online classes, work, trips, breaks: days and times, with or without a reminder |
| Food & water | your meals and times, how much water and how often to remind you, vitamins or meds |
| Gym | your days and time, your workouts (one exercise per line, `Bench press 3x8-10`); it takes turns A, B, A… |
| Study | what you're studying for and when, your lessons in order, which days and times; it tells you if you'll finish in time |
| Countdown | the one date the island counts down to |
| Speed & RAM | Everything or Tery, Lite / Balanced / Full, and every feature with the RAM it adds |

Skip anything you don't need. Run it again any time: **right-click the island → Set up**, or **Start menu → Island Setup**.
Your old files are kept in `backups\` before anything changes.

## Using it
- **Hover** the island: a quick look (music, what's next, widgets).
- **Click** it: your whole day. Tick things off.
- **Right-click** it: move it, Set up, restart, quit.
- **Dashboard**: right-click → Dashboard (or tray → Dashboard). A full-screen clock, music and timers; **Esc** closes it.
- **Win + Alt + Space**: type anything, like `timer 25`, `water 500`, `big exam 20 jan`.

It updates itself from this repo (code only; never your plans or settings).

## Uninstall
Settings → Apps → Island → Uninstall. It asks whether to delete your plans too (No keeps them for next time).

## Other ways
- **Let an AI do it (more than Setup covers):** open an AI app that can use files in the Island folder
  (`%LOCALAPPDATA%\Island` after the installer) and say *"Read AI_SETUP.md and set up Island for me."* It can also
  fill in apps, deadlines, habits and mock-exam schedules.
- **Manual install with your own Python 3.12+:** put this folder somewhere permanent outside OneDrive
  (e.g. `C:\island`) and double-click `setup.bat`.
- **Silent install:** `Island-Setup.exe /VERYSILENT /EDITION=tery /MODE=lite` (`/EDITION=full`, `/MODE=auto|full`).
- **Build the installer yourself:** `installer\build.ps1` (needs Inno Setup 6). GitHub builds, tests and publishes it
  on every change to `installer/`.
