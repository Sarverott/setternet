# Design: a headless chromium for the lab's own pages, through puppeteer

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| the browser sent to the internet or to file:// | URL | scheme and host allowed by list |
| a page downloads files | the page | downloads denied, profile thrown away |
| the browser's sandbox off | launch options | the sandbox stays on; never --no-sandbox |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
