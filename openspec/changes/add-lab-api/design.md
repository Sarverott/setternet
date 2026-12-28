# Design: the lab's state over http, described by openapi

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a local process reads the lab's state | another user on the host | token required on everything but /v1/health |
| timing attack on the token | HTTP | constant-time comparison |
| the API exposed to the LAN | a setting | binding refused on anything but 127.0.0.1 and ::1 |
| a web page calls the API (DNS rebinding, CSRF) | the browser | Host header must be the loopback; no CORS; no cookies |
| secrets in an answer | settings | keys naming PASSWORD, TOKEN, SECRET or KEY are never returned |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
