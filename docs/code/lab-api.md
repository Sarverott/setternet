# The lab API

`seiaic-techlab api serve` answers on `http://127.0.0.1:8750`, read-only, for tools and
agents. Its document is [docs/api/openapi.json](../api/openapi.json) (OpenAPI 3).

```sh
uv run seiaic-techlab api serve                        # 127.0.0.1:8750
uv run seiaic-techlab api token --show                 # the bearer token (secrets/api.token)
curl -H "Authorization: Bearer $(cat secrets/api.token)" http://127.0.0.1:8750/v1/machines
uv run seiaic-techlab api openapi --write              # docs/api/openapi.json again
```

| Endpoint | Token | Answer |
| -------- | ----- | ------ |
| `GET /v1/health` | no | `{"status": "ok", "version": ...}` |
| `GET /v1/settings` | yes | the lab's settings, without any whose name holds PASSWORD, TOKEN, SECRET, KEY or AUTH |
| `GET /v1/console/mode` | yes | `{"mode": "ssh"}` or `"password"` |
| `GET /v1/machines` | yes | the `lab-*` domains of libvirt and their state |
| `GET /v1/openapi.json` | yes | the OpenAPI document |

## Its defences

| Threat | What stops it |
| ------ | ------------- |
| another user of the host reads the lab's state | the token, on every endpoint but health, compared in constant time |
| the API exposed on the LAN | `serve` refuses any address but 127.0.0.1 and ::1 |
| a web page calls it (DNS rebinding, CSRF) | the Host header must be the loopback (400 otherwise); no CORS headers, no cookies |
| a secret in an answer | settings filtered by `guard.public` |
| scripts from a CDN, clickjacking, sniffing | no Swagger UI; `Content-Security-Policy: default-src 'none'`, `X-Frame-Options: DENY`, `nosniff` |
| a huge or chunked body | 413 above 64 KiB, or with `Transfer-Encoding` |

`tests/redteam/test_api_redteam.py` tries each of these. `tests/test_api.py` fails when
`docs/api/openapi.json` is not what the code makes.
