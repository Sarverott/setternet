"""Containers: the argument lists built, with no engine run."""

import json

from seiaic_techlab import containers


def test_run_argv_hardened(tmp_path):
    spec = containers.RunSpec(name="web", image="docker.io/library/nginx:alpine", ports=["127.0.0.1:8088:80"], volumes=["site:/usr/share/nginx/html"], env={"TZ": "UTC"})
    argv = containers.run_argv(spec, "podman", tmp_path)
    assert argv[:5] == ["podman", "run", "--detach", "--name", "web"]
    for hardening in ("--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit=512", "--read-only"):
        assert hardening in argv
    assert argv[argv.index("--") + 1] == "docker.io/library/nginx:alpine"
    assert f"{tmp_path.resolve()}/site:/usr/share/nginx/html:ro" in argv
    assert "TZ=UTC" in argv


def test_digest_and_other_registries():
    assert containers.image("ghcr.io/sarverott/thing@sha256:" + "a" * 64)
    assert containers.image("quay.io/podman/stable:v5")


def test_simple_and_ps():
    assert containers.simple_argv("docker", "stop", "web") == ["docker", "stop", "--", "web"]
    assert containers.ps_argv("podman")[-1] == "{{json .}}"


def test_parse_ps_podman_and_docker():
    podman = json.dumps({"Names": ["web"], "Image": "docker.io/library/nginx:alpine", "State": "running"})
    docker = json.dumps({"Names": "db", "Image": "postgres:17", "State": "exited"})
    assert containers.parse_ps(podman + "\n" + docker + "\nnot json\n") == [
        {"name": "web", "image": "docker.io/library/nginx:alpine", "state": "running"},
        {"name": "db", "image": "postgres:17", "state": "exited"},
    ]
