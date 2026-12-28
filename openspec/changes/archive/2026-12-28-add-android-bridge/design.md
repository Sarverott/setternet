# Design: android devices over adb in pure python

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| ADB to a public address | host | private and loopback addresses only |
| command injection | arguments | quoted argument lists |
| the key leaked | errors | the key's path only, never its content |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
