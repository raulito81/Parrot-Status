# Changelog

## [1.1.3] - 2026-12-01

### Fixed
- The app could get stuck as not connected when the headset's control channel did not open right after it connected. Each failed attempt made macOS report the headset as connected again, which restarted the attempts at once (tens of thousands in a few minutes) instead of trying up to 3 times, 3 seconds apart. It now ignores those repeated reports while it waits to try again.

## [1.1.2] - 2026-11-26

### Fixed
- A "20% of battery remaining" notification appeared right after turning the headset on. The headset reports an empty battery level until it has measured it, and the app read it as 0%; it now waits for the real level.
- The app could stay as not connected, showing an old battery level, when macOS reported the headset as connected again while it was already connected.

## [1.1.1] - 2026-10-29

### Fixed
- The headset was not detected when it connected after the app had started (for example, when the app opens at login and the headset is turned on later). The app now asks macOS for the services of a newly connected audio device and tries again, up to 3 times, 3 seconds apart.
- Connection messages in the system log (Console) are no longer hidden as `<private>`.

## [1.1.0] - 2026-10-28

### Added
- **Noise cancellation on calls:** turns noise cancellation on or off only during phone calls.
- **Concert hall settings:** room (Silent room, Living room, Jazz club, Concert hall) and virtual speaker angle (30° to 180°).
- **Equalizer:** turn it on or off and choose one of its 7 presets (Vocal, Pop, Club, Punchy, Deep, Crystal and the Custom curve saved from the official app). The menu shows the active preset.
- **Pause when removed:** turns the headset's presence sensor on or off.
- **Auto power off:** never, or after 5, 10, 15, 30 or 60 minutes.
- New options only appear when the connected headset answers them, so models without them do not show them.
- Diagnostics mode for the headset API: launch with `--args -ProbeAPI YES` and the answers are saved in `~/Library/Logs/Parrot Status/probe.log`.

### Fixed
- The name and battery level were sometimes missing after connecting, when two answers arrived in the same Bluetooth packet.

## [1.0.0] - 2026-10-28

### Changed
- Builds and runs on current macOS (13 Ventura or later, Apple silicon) with the current Xcode SDK.
- Open at login now uses `SMAppService` and can be turned off from the new "Open at login" menu item (it is turned on the first time the app runs).
- Battery notifications use the `UserNotifications` framework and are shown even while the app is active.
- The Option key now swaps "Battery notifications" for "Battery notifications…" with a native alternate menu item, instead of a global event tap that needed Input Monitoring access.
- Connection errors are logged instead of crashing the app.

### Added
- Bluetooth usage description and entitlement, which macOS requires to let the app talk to the headphones.

### Removed
- Sparkle updates: they pointed to the original project's feed and the bundled framework was Intel-only.
- "Move to Applications" prompt (the `lets-move-cocoa` submodule).
- "Touch control support for all Apps": it unloaded `com.apple.rcd`, which System Integrity Protection no longer allows, and the source it needed was not in the repository.
