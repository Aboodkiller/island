# Island for Mac: what the notch apps do, and how

Studied December 2026: Boring Notch (source, ~19.6k lines of Swift), NotchDrop (source), mediaremote-adapter (source),
MewNotch (source), and the closed apps NotchNook, Alcove, DynamicLake Pro, Atoll, NotchNest from their sites and reviews.

## The field

| App | Price | What it does well | Missing |
|---|---|---|---|
| Boring Notch | free, open source | music + visualizer + (beta) synced lyrics, HUD replacement, file shelf + AirDrop, calendar, camera mirror, battery, gestures | timers, notifications, weather; "rough edges" |
| NotchNook | $15-25 | file tray + AirDrop, music, calendar with join buttons, Pomodoro + to-dos, lyrics (Pro), camera mirror, widgets | notifications |
| Alcove | $13-15 | the smoothest iPhone-like animations, swipe gestures, HUDs, notifications, live activities, lock-screen widgets | no shelf, no timers, no calendar |
| DynamicLake Pro | $13-14 | messenger notifications (WhatsApp, iMessage, Slack) with quick reply, drop actions, calendar, timers, clipboard | HUD |
| Atoll | free | live activities (media, focus, screen recording, battery), lock-screen widgets, system stats, clipboard | needs a notch |

What reviewers keep praising: **the motion** (Alcove), **the closed notch growing "wings"** when something is live
(album art on the left of the camera, a visualizer on the right), **hover to open**, and **a file shelf you drop onto**.
What they complain about: rough edges, battery/CPU from visualizers and constant polling, too many settings.

Island already does more than any of them: plan + countdown, focus/Pomodoro with a flip clock, timers, synced lyrics
(several providers), water, prayer times, system stats, launcher, command bar, dashboard, phone deck, file shelf.

## How Boring Notch is built (the parts worth copying)

- **The window**: one borderless `NSPanel` (`.nonactivatingPanel`), `level = .mainMenu + 3` (above the menu bar),
  `collectionBehavior = [.fullScreenAuxiliary, .stationary, .canJoinAllSpaces, .ignoresCycle]`, `hasShadow = false`,
  `canBecomeKey = false`, clear background. Fixed size **640 x 210** pinned top-center; the notch shape is drawn inside
  it. Clicks on transparent pixels fall through to the menu bar.
- **Notch size**: width = `screen.frame.width - auxiliaryTopLeftArea.width - auxiliaryTopRightArea.width + 4`,
  height = `screen.safeAreaInsets.top` (about 32 pt). No notch: a 185 x 32 pill at the top center.
- **The shape**: the top corners curve *outward* (inverted radius 6 closed, 19 open) so the island grows out of the
  bezel; bottom corners 14 closed, 24 open. Black fill, a 1 px black line over the top edge.
- **Motion**: open = spring(response 0.42, damping 0.8); close = spring(0.45, 1.0). Hover needs 0.3 s before it
  opens. Haptic tick on open. Two-finger swipe down opens, swipe up closes.
- **Closed + live**: music shows as wings: 20 x 20 cover left of the camera, a black spacer as wide as the notch,
  a spectrum visualizer on the right. Battery charging: text left, battery right. Volume/brightness: an inline HUD in
  the wings (icon left, bar right).
- **Now playing on macOS 15.4+**: Apple locked MediaRemote to entitled clients. The fix everyone uses is
  `mediaremote-adapter` (BSD-3): `/usr/bin/perl mediaremote-adapter.pl MediaRemoteAdapter.framework stream` prints
  JSON lines (title, artist, album, duration, elapsedTime, artworkData base64, playbackRate, bundleIdentifier);
  `send <n>` controls play/pause/next/prev, `seek <s>` seeks. Works with every player, browsers included.
- **HUD replacement**: a `CGEventTap` swallows the volume/brightness keys (needs Accessibility), then sets volume via
  CoreAudio and brightness via the private DisplayServices.
- **Battery**: IOKit power-source notifications; **Calendar**: EventKit; **Mirror**: AVCaptureSession;
  **Shelf**: drag & drop + `NSSharingService(named: .sendViaAirDrop)`.

## What Island for Mac does with this

The island's code is one codebase: `island2.py` (the brain) + `ui.html` (everything you see). The Windows-only parts are
already behind `WIN` checks. So the Mac version is **the same island**, not a lookalike: every feature comes along,
and a Mac layer (`island_mac.py`) supplies what Windows supplied:

| Windows | Mac |
|---|---|
| frameless always-on-top Qt window | the same window turned into a Boring-Notch-style panel via PyObjC (menu-bar level + 3, all Spaces, fullscreen apps, never steals focus) |
| SMTC (Spotify/any player) | mediaremote-adapter stream (any player) |
| GetLastInputInfo | `CGEventSourceSecondsSinceLastEventType` |
| foreground window | `NSWorkspace.frontmostApplication` |
| volume (pycaw) | CoreAudio / AppleScript |
| battery (WMI) | `psutil` / IOKit |
| Start-menu apps | `/Applications` + `NSWorkspace` icons |
| installer + Island Setup | `Island.app` in a DMG; data in `~/Library/Application Support/Island` |

On a notched MacBook the closed island **is the notch**: black, inverted top corners, as tall as the notch, and the
live stuff sits in wings on both sides of the camera (cover left, timer/eq right) because nothing can be shown behind
the camera. Hover opens it (0.3 s), a two-finger swipe down opens it, up closes it.

Known limits on Mac: mirroring other apps' notifications isn't possible (macOS keeps the notification database
private); a new install needs one "Open Anyway" because the app isn't notarized (same as Boring Notch).

## Tested on a real Mac (GitHub's macOS 15 runner, every push)

`mac/ci_shots.py` runs the island on the runner with a pretend 185x32 notch and checks it the way a person would:

| What | Result |
|---|---|
| Window | NSPanel level 27 over the menu bar, all Spaces, alpha 1, on screen; Qt resets the level, a 1 s keeper puts it back |
| Closed island | wings around the camera, content measured symmetric; ears (inverted corners) blend into the menu bar |
| Hover / click | real mouse events (CGEventPost): hover opens the drawer, leaving closes it, a click opens the panel. Qt 6.12's own tracking area is already `ActiveAlways` (0x287), so hover works while Island isn't the active app |
| Now playing | a stand-in player (AVPlayer + MPNowPlayingInfoCenter, like Spotify) shows up with title, artist, time; pause/play from the island reach it (MRMediaRemoteSendCommand). The adapter's `stream` never heard a player start on the runner (only its first state), so a `get` safety net runs until the stream proves alive |
| Volume HUD | Core Audio read 4x a second: a volume change shows in the notch |
| Under the notch | toasts, live activities, the command bar etc. start below the camera |
| Built app | Island.app 400 MB / DMG 170 MB (arm64 only, framework duplicates de-linked, dev tools gone), launches from Application Support, ~460 MB RSS |

The runner draws at ~2 fps (no GPU), so the shots wait for the island's spring to settle before taking a picture.
