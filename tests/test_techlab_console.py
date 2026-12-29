import shutil
import string

import pytest

from seiaic_techlab import console


def test_mode_of():
    assert console.mode_of(None) == "ssh"
    assert console.mode_of("") == "ssh"
    assert console.mode_of(" Password ") == "password"
    with pytest.raises(ValueError):
        console.mode_of("open")


@pytest.mark.parametrize("length", [32, 33, 64])
def test_generated_password_has_every_kind_of_character(length):
    for _ in range(50):
        password = console.generate_password(length)
        assert len(password) == length
        assert set(password) <= set(console.ALPHABET)
        assert " " not in password and all(c in string.printable for c in password)
        for group in (string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation):
            assert any(c in group for c in password)


def test_generated_passwords_differ_and_are_never_short():
    assert len({console.generate_password() for _ in range(100)}) == 100
    with pytest.raises(ValueError):
        console.generate_password(31)


def test_ensure_password_is_kept_private_and_reused(tmp_path):
    first, made = console.ensure_password(tmp_path)
    path = tmp_path / console.PASSWORD_FILE
    assert made and path.read_text().strip() == first
    assert path.stat().st_mode & 0o777 == 0o600
    assert path.parent.stat().st_mode & 0o777 == 0o700
    again, made = console.ensure_password(tmp_path)
    assert (again, made) == (first, False)


@pytest.mark.skipif(not shutil.which("openssl"), reason="openssl makes the hash")
def test_shadow_hash_is_sha512_crypt():
    digest = console.shadow_hash(console.generate_password())
    assert digest.startswith("$6$")
    assert digest != console.shadow_hash("other")


def test_connect_command():
    assert console.connect_command("ssh", "gateway") == ["virsh", "-c", "qemu:///system", "console", "lab-gateway"]
    assert console.connect_command("password", "client")[-1].endswith("4502")
    with pytest.raises(ValueError):
        console.connect_command("ssh", "nobody")
