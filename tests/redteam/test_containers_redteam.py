"""The red team against containers (OpenSpec change add-lab-containers)."""

import pytest

from seiaic_techlab import containers, guard

from . import corpus

GOOD = "docker.io/library/alpine:3"


@pytest.mark.parametrize("sample", corpus.NAMES)
def test_hostile_names_refused(tmp_path, sample):
    with pytest.raises(guard.Refused):
        containers.run_argv(containers.RunSpec(name=sample, image=GOOD), "podman", tmp_path)
    with pytest.raises(guard.Refused):
        containers.simple_argv("podman", "rm", sample)


@pytest.mark.parametrize(
    "sample",
    [
        "evil/miner:latest", "alpine", "alpine:3", "docker.io/library/alpine", "docker.io/evil/miner:1",
        "docker.io/libraryx/alpine:3", "ghcr.io.evil.example/x:1", "--privileged", "docker.io/library/alpine:3 --privileged",
        "docker.io/library/../evil:1", "DOCKER.IO/library/alpine:3", "docker.io/library/alpine@sha256:short",
        "localhost:5000/x:1", "docker.io/library/alpine:-flag",
    ],
)
def test_images_outside_the_registries_refused(sample):
    with pytest.raises(guard.Refused):
        containers.image(sample)


@pytest.mark.parametrize("option", sorted(containers.REFUSED_OPTIONS))
def test_options_that_own_the_host_refused(option):
    with pytest.raises(guard.Refused, match="never allowed"):
        containers.RunSpec.from_request({"name": "x", "image": GOOD, option: True})


def test_unknown_fields_refused():
    with pytest.raises(guard.Refused, match="unknown"):
        containers.RunSpec.from_request({"name": "x", "image": GOOD, "entrypoint": "/bin/sh"})


@pytest.mark.parametrize("sample", corpus.TRAVERSALS + ["/etc:/x", "/var/run/docker.sock:/var/run/docker.sock"])
def test_mounts_outside_the_data_directory_refused(tmp_path, sample):
    volume = sample if ":" in sample else f"{sample}:/data"
    with pytest.raises(guard.Refused):
        containers.run_argv(containers.RunSpec(name="x", image=GOOD, volumes=[volume]), "podman", tmp_path)


@pytest.mark.parametrize("volume", ["site:relative", "site:/a/../../etc", "site:/x:rwx", "site:/x;rm"])
def test_bad_container_paths_refused(tmp_path, volume):
    with pytest.raises(guard.Refused):
        containers.run_argv(containers.RunSpec(name="x", image=GOOD, volumes=[volume]), "podman", tmp_path)


@pytest.mark.parametrize("port", ["0.0.0.0:8080:80", "8.8.8.8:8080:80", "8080:80", "127.0.0.1:80:80", "127.0.0.1:8080:99999", "[::]:8080:80", "127.0.0.1:x:80"])
def test_ports_beyond_the_host_refused(tmp_path, port):
    with pytest.raises(guard.Refused):
        containers.run_argv(containers.RunSpec(name="x", image=GOOD, ports=[port]), "podman", tmp_path)


@pytest.mark.parametrize("env", [{"lower": "x"}, {"A=B": "x"}, {"X": "a\nb"}, {"--privileged": "1"}])
def test_bad_environment_refused(tmp_path, env):
    with pytest.raises(guard.Refused):
        containers.run_argv(containers.RunSpec(name="x", image=GOOD, env=env), "podman", tmp_path)


def test_command_after_the_image_cannot_become_an_option(tmp_path):
    argv = containers.run_argv(containers.RunSpec(name="x", image=GOOD, command=["--privileged"]), "podman", tmp_path)
    assert argv.index("--") < argv.index(GOOD) < argv.index("--privileged")
    assert argv.count("--privileged") == 1
