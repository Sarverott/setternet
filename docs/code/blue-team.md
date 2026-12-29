# The blue team: how the code defends itself

Every part of seiaic-techlab treats what comes from outside as hostile until a check says
otherwise: command-line arguments, HTTP requests, MCP tool calls, settings, and the answers
of models and machines. Deny by default, allow by list.

## The shared checks

`src/seiaic-techlab/seiaic_techlab/guard.py` holds the checks every part uses. Each raises
`Refused` with the rule it applied, never the value of a secret.

| Check | It lets through | It stops |
| ----- | --------------- | -------- |
| `name` | `[a-z0-9][a-z0-9_.-]{0,62}` | options passed as names (`--privileged`), paths, second commands |
| `argv`, `remote_command` | a list of string arguments, quoted for a remote shell | shell strings, NUL, `; reboot` turned into a command |
| `below` | a path inside its root after `..` and links are followed | `../../etc/passwd`, links out of the root |
| `url` | http(s) to allowed hosts, no user in the URL, no forbidden address after resolving | SSRF to cloud metadata, `file://`, `gopher://`, DNS rebinding to link-local |
| `private_address` | loopback and private addresses | public, link-local, multicast, unspecified |
| `no_control`, `bounded` | text without control characters, of a bounded length | header and log injection, floods |
| `public` | settings whose names hold no PASSWORD, TOKEN, SECRET, KEY, AUTH | secrets in answers and tool results |
| `loopback_bind` | 127.0.0.1, ::1, localhost | a service exposed on the LAN |

## The red team's samples

`tests/redteam/corpus.py` is a list of hostile inputs by kind: names, injections, traversals,
URLs, hosts, headers, listen addresses. `tests/redteam/test_*.py` throws every sample at the
check of its kind and expects a refusal. A sample is added whenever an attack is met or read
about, and never removed. Every part of seiaic-techlab adds the samples of its own threats
(OpenSpec: each change's `design.md` has a threat table).

## The scans

| Command | What it does | When |
| ------- | ------------ | ---- |
| `task scan` | bandit, Python's static security scan, on `src/seiaic-techlab` and `scripts/devtools`; any finding fails | every commit (`task check`) and every pull request |
| `task secrets:scan` | trufflehog over the whole git history | by hand, before a release |
| GitGuardian | secrets in every commit of a pull request | every pull request |

`task scan` skips only the four findings of the pattern the project chose on purpose
(importing subprocess, running a program from an argument list, exec without a shell, a
program found on PATH). `tests/redteam/test_scan_redteam.py` proves that `shell=True`,
`os.system`, `pickle.loads`, `eval` and `yaml.load` still fail it.
