"""A stand-in music app for the Mac test: plays a clip with AVPlayer and tells macOS what's playing (like Spotify does),
answering play / pause from the system's media controls. Usage: python mac/ci_player.py <audio file> [seconds]
Needs pyobjc-framework-AVFoundation + pyobjc-framework-MediaPlayer (the test installs them; Island itself doesn't)."""
import sys

import AVFoundation
import MediaPlayer
from Foundation import NSURL, NSDate, NSRunLoop

clip = sys.argv[1]
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 90
player = AVFoundation.AVPlayer.playerWithURL_(NSURL.fileURLWithPath_(clip))
center = MediaPlayer.MPNowPlayingInfoCenter.defaultCenter()


def publish(playing):
    t = player.currentTime()
    pos = float(t.value) / t.timescale if getattr(t, "timescale", 0) else 0.0
    center.setNowPlayingInfo_({
        MediaPlayer.MPMediaItemPropertyTitle: "Island test song",
        MediaPlayer.MPMediaItemPropertyArtist: "The Mac runner",
        MediaPlayer.MPMediaItemPropertyAlbumTitle: "CI",
        MediaPlayer.MPMediaItemPropertyPlaybackDuration: 60.0,
        MediaPlayer.MPNowPlayingInfoPropertyElapsedPlaybackTime: pos,
        MediaPlayer.MPNowPlayingInfoPropertyPlaybackRate: 1.0 if playing else 0.0,
    })
    center.setPlaybackState_(1 if playing else 2)          # MPNowPlayingPlaybackStatePlaying / Paused
    print("player:", "playing" if playing else "paused", flush=True)


def on_play(_ev):
    player.play()
    publish(True)
    return 0                                               # MPRemoteCommandHandlerStatusSuccess


def on_pause(_ev):
    player.pause()
    publish(False)
    return 0


def on_toggle(ev):
    return on_pause(ev) if player.rate() > 0 else on_play(ev)


cc = MediaPlayer.MPRemoteCommandCenter.sharedCommandCenter()
cc.playCommand().addTargetWithHandler_(on_play)
cc.pauseCommand().addTargetWithHandler_(on_pause)
cc.togglePlayPauseCommand().addTargetWithHandler_(on_toggle)
player.play()
publish(True)
NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(secs))
