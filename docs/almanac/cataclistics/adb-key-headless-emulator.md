# An ADB key cannot be allowed on a headless emulator (open)

- **Met:** 2026-12-28, #63, trying the Android bridge on this host's emulator.
- **Topic:** [code](../solutions/code.md)
- **State:** open: the bridge is tested with fake devices only.

## What happened

The emulator `Medium_Phone_API_37.0`, started with `-no-window`, listened on 127.0.0.1:5555.
`seiaic-techlab android info` timed out waiting; the SDK's own `adb` listed the device as
`unauthorized`, with its usual hint to "check for a confirmation dialog on your device". With
`LAB_ANDROID_KEY=~/.android/adbkey` too.

## Why

The image has `ro.adb.secure` on: a new key must be allowed on the device's screen, and a
headless emulator has none to answer. While the emulator's own adb server ran, it also held
the emulator's single ADB connection (`adb kill-server` freed it).

## What to do

- Open: allow the key once with a window (`emulator -avd <name>`, then tick "always allow"),
  or use an image without `ro.adb.secure` (an AOSP or userdebug image), then try
  `android info 127.0.0.1:5555` again.
- Stop the SDK's adb server before using adb-shell against an emulator.
- The bridge says it clearly now: "no answer; allow the key on the device, or set
  LAB_ANDROID_KEY".
