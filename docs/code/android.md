# Android over ADB

`seiaic-techlab android` talks to Android devices and emulators over ADB/TCP with
adb-shell, in pure Python: no SDK, no adb server.

```sh
uv run seiaic-techlab android key                        # secrets/adbkey made when missing
uv run seiaic-techlab android info 10.88.0.60            # maker, model, Android version
uv run seiaic-techlab android shell 10.88.0.60 -- pm list packages
```

The device asks its user once to allow the lab's key. `LAB_ANDROID_KEY` can name another
key pair instead (for example `~/.android/adbkey`).

## Its defences

| Threat | What stops it |
| ------ | ------------- |
| ADB to a device on the internet | loopback and private addresses only (`guard.private_address`) |
| shell injection through an argument | arguments quoted one by one (`guard.remote_command`) |
| a device that never answers, or floods | timeouts, and output cut at 1 MiB |
| escape sequences in a device's output | taken out before printing |
| the key leaked | `secrets/adbkey` is 0600 and never printed |

## Tried, and not

Tested with fake devices: addresses, keys, quoting, the red team's hosts and injections, and
an unauthorized device's clear message. **Not tried on a real device:** this host's emulator
(API 37) shows the key's confirmation on its screen, which a headless emulator cannot
answer; the SDK's own adb got `unauthorized` too. Almanac:
[adb-key-headless-emulator](../almanac/cataclistics/adb-key-headless-emulator.md).
