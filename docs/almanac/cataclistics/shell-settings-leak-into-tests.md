# The shell's lab settings leaked into the tests

- **Met:** 2026-12-28, #57, a test passing under `pytest` and failing under `task check`.
- **Topic:** [code](../solutions/code.md)

## What happened

`tests/test_ai.py` wrote its own `.env.example` with `LAB_AI_MODEL=tiny`. Under `task`, the
root Taskfile had already put `.env.example` into the environment (`LAB_AI_MODEL=` empty),
and the settings take the shell first, so the test saw no model.

## Why

The order shell, `.env`, `.env.example` is right for the lab, and wrong for a test that
brings its own files.

## What to do

- `tests/conftest.py` clears every `LAB_*` and `OPENWRT_*` variable for each test (autouse).
- A test that is about the shell's precedence sets the variable itself with `monkeypatch`.
- Run `task check`, not only `pytest`, before a commit: the hook runs the former.
