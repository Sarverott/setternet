import pytest

from seiaic_techlab import config


def test_parse_skips_comments_and_takes_quotes_off():
    text = '# a comment\n\nA=1\nexport B="two words"\nC=\'x=y\'\nD=\nnot a pair\n'
    assert config.parse(text) == {"A": "1", "B": "two words", "C": "x=y", "D": ""}


def test_load_order_example_then_env_then_shell(tmp_path):
    (tmp_path / ".env.example").write_text("MODE=ssh\nLEN=32\nONLY_EXAMPLE=1\n")
    (tmp_path / ".env").write_text("MODE=password\nLEN=40\n")
    got = config.load(tmp_path, environ={"LEN": "48", "UNKNOWN": "x"})
    assert got == {"MODE": ("password", ".env"), "LEN": ("48", "shell"), "ONLY_EXAMPLE": ("1", ".env.example")}
    assert config.get(tmp_path, "MODE", environ={}) == "password"
    assert config.get(tmp_path, "MISSING", "fallback", environ={}) == "fallback"
    with pytest.raises(KeyError):
        config.get(tmp_path, "MISSING", environ={})


def test_without_env_the_example_counts(tmp_path):
    (tmp_path / ".env.example").write_text("MODE=ssh\n")
    assert config.get(tmp_path, "MODE", environ={}) == "ssh"


def test_init_makes_env_once_and_private(tmp_path):
    (tmp_path / ".env.example").write_text("MODE=ssh\n")
    assert config.init(tmp_path) is True
    assert (tmp_path / ".env").read_text() == "MODE=ssh\n"
    assert (tmp_path / ".env").stat().st_mode & 0o777 == 0o600
    (tmp_path / ".env").write_text("MODE=password\n")
    assert config.init(tmp_path) is False
    assert (tmp_path / ".env").read_text() == "MODE=password\n"


def test_stamp_changes_only_with_the_settings(tmp_path):
    (tmp_path / ".env.example").write_text("MODE=ssh\n")
    stamp = tmp_path / "out" / ".settings"
    assert config.stamp(tmp_path, stamp, environ={}) is True
    assert config.stamp(tmp_path, stamp, environ={}) is False
    assert config.stamp(tmp_path, stamp, environ={"MODE": "password"}) is True
    assert stamp.read_text() == "MODE=password\n"


def test_find_root(tmp_path):
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github" / "bos.json").write_text("{}")
    (tmp_path / "a" / "b").mkdir(parents=True)
    assert config.find_root(tmp_path / "a" / "b") == tmp_path.resolve()
