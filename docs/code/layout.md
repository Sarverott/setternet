# The code: seiaic-techlab (Python) and the core (C + Rust)

| Where | Language | What | Built and checked by |
| ----- | -------- | ---- | -------------------- |
| `src/seiaic-techlab/` | Python | the lab's control plane: settings, consoles, remote commands, the API, containers, the AI bridge, the MCP server, Android; the command `seiaic-techlab` | `uv sync --all-extras`, `task check` (bandit, pytest with the red team) |
| `scripts/browser/` | JavaScript (Node) | the lab's browser: Puppeteer driving the host's Chromium | `task browser:test` |
| `src/setternet/` | C and Rust | the core, one static library `libsetternet_core.a` with a C ABI (`include/setternet.h`) | `task core:build`, `task core:test` |

## seiaic-techlab

Python cannot import a name with a hyphen, so `src/seiaic-techlab/` holds the package
`seiaic_techlab/` (uv_build `module-root` in `pyproject.toml`). Its modules:

| Module | Command | Extra | Page |
| ------ | ------- | ----- | ---- |
| `config.py` | `seiaic-techlab config show\|get\|init\|stamp` | none | this page |
| `console.py` | `seiaic-techlab console mode\|password\|connect` | none | [lab/security.md](../lab/security.md) |
| `builders.py` | `seiaic-techlab build openwrt <role> --into <dir>` | none | [lab/gateway.md](../lab/gateway.md) |
| `guard.py` | (used by every module) | none | [blue-team.md](blue-team.md) |
| `remote.py` | `seiaic-techlab ssh run\|trust\|forget\|fingerprint` | `ssh` (paramiko) | [remote-commands.md](remote-commands.md) |
| `api.py` | `seiaic-techlab api serve\|token\|openapi` | `api` (FastAPI, uvicorn) | [lab-api.md](lab-api.md) |
| `containers.py` | `seiaic-techlab containers ps\|run\|stop\|rm` | none (the `podman` command) | [containers.md](containers.md) |
| `ai.py` | `seiaic-techlab ai models\|chat` | `ai` (httpx) | [ai-bridge.md](ai-bridge.md) |
| `mcp_server.py` | `seiaic-techlab mcp serve` | `mcp` (MCP SDK 2.x) | [mcp.md](mcp.md) |
| `android.py` | `seiaic-techlab android key\|info\|shell` | `android` (adb-shell, rsa) | [android.md](android.md) |
| `cli.py`, `__main__.py` | `seiaic-techlab`, `python -m seiaic_techlab` | none | |
| `_cz.py` | (commitizen's `bos` version provider) | dev | [workflow/versioning-and-releases.md](../workflow/versioning-and-releases.md) |

Each heavy library is an optional extra, imported only inside the functions that use it;
`task init` and CI install them all (`uv sync --all-extras`). Every part was planned in
`openspec/` first ([workflow/planning.md](../workflow/planning.md)).

The settings come from the shell, then `.env` (yours, gitignored), then `.env.example`
(the defaults, committed), the same order Task uses.

## The core

```
Cargo.toml                 the Rust part: crate setternet, lib at src/setternet/lib.rs (staticlib + rlib)
CMakeLists.txt             runs cargo, builds the C part, links both into libsetternet_core.a; ctest
src/setternet/lib.rs       Rust: setternet_core_version(), setternet_console_mode()
src/setternet/core.c       C: setternet_banner(), setternet_console_mode_name(), calling Rust
src/setternet/include/setternet.h   the one header of both
tests/core/test_core.c     C calls Rust; the Rust version equals the project's
```

- `task core:build`: `cmake -S . -B build`, then `cmake --build build` (cargo builds into
  `build/cargo/`).
- `task core:test`: `cargo test` (Rust's own tests), then `ctest` (the C test). CI runs
  it on every pull request.
- **One version.** CMake reads `.github/bos.json` itself. `Cargo.toml` is one of the
  files commitizen bumps (`task version` lists it). The C test fails if the two differ.
- **Rust calls into C** is not wired yet. It needs the C part built before cargo (a
  `build.rs` with the `cc` crate, or CMake handing cargo the library). It comes with the
  first real use. `Cargo.lock` is not kept while the core has no dependencies.
- Needs: a C compiler, CMake 3.25+, and Rust (cargo) with edition 2024 (Rust 1.85+).
