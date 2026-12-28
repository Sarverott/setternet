# The code: seiaic-techlab (Python) and the core (C + Rust)

| Where | Language | What | Built and checked by |
| ----- | -------- | ---- | -------------------- |
| `src/seiaic-techlab/` | Python | the lab's control: settings, consoles, later creation, inspection and destruction of the lab; the command `seiaic-techlab` | `uv sync`, `task test` (pytest) |
| `src/setternet/` | C and Rust | the core, one static library `libsetternet_core.a` with a C ABI (`include/setternet.h`) | `task core:build`, `task core:test` |

## seiaic-techlab

Python cannot import a name with a hyphen, so `src/seiaic-techlab/` holds the package
`seiaic_techlab/` (uv_build `module-root` in `pyproject.toml`). What it does today:

```sh
uv run seiaic-techlab config                 # the settings that count, and where each comes from
uv run seiaic-techlab config init            # .env made from .env.example when missing
uv run seiaic-techlab console mode           # LAB_CONSOLE_MODE, checked (ssh or password)
uv run seiaic-techlab console password       # secrets/console-root.password made when missing
task lab:console -- gateway                  # the console, by the mode
```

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
