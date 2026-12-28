# Android devices over ADB in pure Python

## Why

Phones and emulators are test guests too (and a toy). adb-shell talks ADB without the SDK's server, with the lab's own key.

## What Changes

- `seiaic-techlab android shell <host[:port]> -- <argv...>` and `android info` through adb-shell over TCP.
- The lab's ADB key in `secrets/adbkey` (made when missing).
- Devices on private or loopback addresses only; commands as quoted argument lists, timeout, output cap.

## Capabilities

### New Capabilities

- `android-bridge`: Commands on Android devices over ADB/TCP with the lab's key.

### Modified Capabilities

None.

## Out of scope

USB (needs libusb), installing apps, screen mirroring.

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
