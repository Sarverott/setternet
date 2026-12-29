"""The red team against the shared checks: every hostile sample must be refused."""

import pytest

from seiaic_techlab import guard

from . import corpus

ALLOWED = ["127.0.0.1", "localhost", "*.lab.internal"]


def fake_resolve(table):
    return lambda host: table.get(host, ["127.0.0.1"])


@pytest.mark.parametrize("sample", corpus.NAMES)
def test_names_refused(sample):
    with pytest.raises(guard.Refused):
        guard.name(sample)


@pytest.mark.parametrize("sample", corpus.INJECTIONS)
def test_injections_stay_one_argument(sample):
    # quoted for the remote shell: a POSIX shell splits it back into exactly these arguments
    import shlex

    line = guard.remote_command(["echo", sample])
    assert shlex.split(line) == ["echo", sample]


@pytest.mark.parametrize("sample", corpus.TRAVERSALS)
def test_traversals_refused(tmp_path, sample):
    root = tmp_path / "data"
    root.mkdir()
    with pytest.raises(guard.Refused):
        guard.below(root, sample)


def test_symlink_out_of_root_refused(tmp_path):
    root = tmp_path / "data"
    root.mkdir()
    (root / "link").symlink_to("/etc")
    with pytest.raises(guard.Refused):
        guard.below(root, "link/passwd")


@pytest.mark.parametrize("sample", corpus.URLS)
def test_urls_refused(sample):
    resolve = fake_resolve({"127.0.0.1": ["127.0.0.1"], "localhost": ["127.0.0.1"]})
    with pytest.raises(guard.Refused):
        guard.url(sample, ALLOWED, resolve=resolve)


def test_allowed_name_resolving_to_metadata_refused():
    # DNS rebinding: an allowed-looking name that resolves to the metadata address
    resolve = fake_resolve({"ai.lab.internal": ["169.254.169.254"]})
    with pytest.raises(guard.Refused):
        guard.url("http://ai.lab.internal/v1", ALLOWED, resolve=resolve)


@pytest.mark.parametrize("sample", corpus.HOSTS)
def test_public_and_special_hosts_refused(sample):
    with pytest.raises(guard.Refused):
        guard.private_address(sample, resolve=lambda h: [h])


@pytest.mark.parametrize("sample", corpus.HEADERS)
def test_header_values_refused(sample):
    with pytest.raises(guard.Refused):
        guard.no_control(sample)


@pytest.mark.parametrize("sample", corpus.BINDS)
def test_binds_refused(sample):
    with pytest.raises(guard.Refused):
        guard.loopback_bind(sample)
