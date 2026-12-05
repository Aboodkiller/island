# Island

A Dynamic-Island-style widget for Windows: your day plan, study blocks, gym, water, music player with live lyrics,
volume/brightness, timers, notifications, desktop widgets and a phone remote, all in one pill at the top of the screen.

## Install (Windows 10/11)
1. Download **[Island-Setup.exe](https://github.com/Aboodkiller/island/releases/latest/download/Island-Setup.exe)** and run it.
2. Windows may say *"Windows protected your PC"*: click **More info**, then **Run anyway** (the installer isn't code-signed).
3. Click through: Next, Install, Finish. No admin rights, and no Python or anything else to install first: it brings its own.

Island starts at the top of your screen and opens **Island Setup** the first time.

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

Skip anything you don't need. Run it again any time: **right-click the island → Set up**, or **Start menu → Island Setup**.
Your old files are kept in `backups\` before anything changes.

## Using it
- **Hover** the island: a quick look (music, what's next, widgets).
- **Click** it: your whole day. Tick things off.
- **Right-click** it: move it, Set up, restart, quit.
- **Win + Alt + Space**: type anything, like `timer 25`, `water 500`, `big exam 20 jan`.

It updates itself from this repo (code only; never your plans or settings).

## Uninstall
Settings → Apps → Island → Uninstall. It asks whether to delete your plans too (No keeps them for next time).

## Other ways
- **Let an AI do it (more than Setup covers):** open Claude Code or another AI that can use files in the Island folder
  (`%LOCALAPPDATA%\Island` after the installer) and say *"Read AI_SETUP.md and set up Island for me."* It can also
  fill in apps, deadlines, habits and mock-exam schedules.
- **Manual install with your own Python 3.12+:** put this folder somewhere permanent outside OneDrive
  (e.g. `C:\island`) and double-click `setup.bat`.
- **Build the installer yourself:** `installer\build.ps1` (needs Inno Setup 6). GitHub builds, tests and publishes it
  on every change to `installer/`.
