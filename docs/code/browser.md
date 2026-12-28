# The lab's browser

A headless Chromium driven by Puppeteer (`puppeteer-core`, which brings no browser of its
own: it drives the host's Chromium). It opens the lab's own pages only, to check the
services of phase 2 and 3 (Traefik, Gitea, Wiki.js) as a browser sees them.

```sh
task browser:snapshot -- http://127.0.0.1:8750/v1/health
# {"url": ..., "title": ..., "screenshot": "data/screens/127.0.0.1-<time>.png", "blocked": [...]}
task browser:test        # the allow-list against the red team's URLs
```

`CHROME_PATH` names the browser; otherwise `chromium`, `chromium-browser` or
`google-chrome` on PATH. Screenshots go to `data/screens/` (gitignored).

## Its defences

| Threat | What stops it |
| ------ | ------------- |
| the browser sent to the internet, `file://`, `data:`, `javascript:` | the URL must pass `scripts/browser/allow.mjs`: http(s) to localhost, 127.0.0.1, [::1] or `*.lab.internal` |
| a lab page makes the browser fetch elsewhere (trackers, cloud metadata) | every request of the page passes the same check; the others are aborted and listed in `blocked` |
| a page downloads files | downloads denied (`Browser.setDownloadBehavior`) |
| state kept between runs | a fresh profile under `data/browser/`, removed after each run (a snap's Chromium cannot see `/tmp`) |
| the sandbox turned off | never `--no-sandbox` |

Tried on this host (Chromium 159, snap): a local page that loads an image from
`example.com` and fetches `169.254.169.254` was saved, with both requests blocked;
`file:///etc/passwd` and `https://example.com` were refused before the browser started.
