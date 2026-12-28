"""What the shared checks let through (the red team checks what they refuse)."""

import pytest

from seiaic_techlab import guard


def test_good_names():
    for good in ("traefik", "litellm-1", "a.b_c", "x" * 63, "0"):
        assert guard.name(good) == good


def test_below(tmp_path):
    (tmp_path / "a").mkdir()
    assert guard.below(tmp_path, "a/b.txt") == (tmp_path / "a" / "b.txt").resolve()
    assert guard.below(tmp_path, str(tmp_path / "a")) == (tmp_path / "a").resolve()


def test_url_allowed():
    resolve = lambda h: ["10.88.0.20"]  # noqa: E731
    assert guard.url("https://ai.lab.internal/v1", ["*.lab.internal"], resolve=resolve)
    assert guard.url("http://127.0.0.1:11434/v1", ["127.0.0.1"], resolve=lambda h: ["127.0.0.1"])
    with pytest.raises(guard.Refused):
        guard.url("https://lab.internal/", ["*.lab.internal"], resolve=resolve)  # the suffix itself is not under it


def test_private_address():
    assert guard.private_address("10.0.0.5", resolve=lambda h: [h]) == ["10.0.0.5"]
    assert guard.private_address("127.0.0.1", resolve=lambda h: [h])
    assert guard.private_address("fd12::1", resolve=lambda h: [h])


def test_public_settings_drop_secrets():
    got = guard.public({"LAB_CONSOLE_MODE": "ssh", "LAB_API_TOKEN": "x", "AI_KEY": "y", "DB_PASSWORD": "z"})
    assert got == {"LAB_CONSOLE_MODE": "ssh"}


def test_argv_and_bounded():
    with pytest.raises(guard.Refused):
        guard.argv([])
    with pytest.raises(guard.Refused):
        guard.bounded("x" * 11, 10)
    assert guard.loopback_bind("127.0.0.1") == "127.0.0.1"
