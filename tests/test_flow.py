import json

import pytest

import flow as devflow


@pytest.mark.parametrize(
    ("branch", "kind", "into"),
    [
        ("master", "station", None),
        ("development", "station", None),
        ("dev/Sarverott", "member", "development"),
        ("dev/Cleo", "member", "development"),
        ("dev-Cleo/feature/openwrt-gateway-vm", "issue", "dev/Cleo"),
        ("dev-Sarverott/bug/wg0-mtu", "issue", "dev/Sarverott"),
        ("dev-Sarverott/inquiry/logseq-sync", "issue", "dev/Sarverott"),
        ("dependabot/uv/commitizen-4.22", "bot", "dev/dependabot"),
        ("dev-Cleo/chore/x", "unknown", None),
        ("dev-Cleo/feature/Bad_Title", "unknown", None),
        ("feature/x", "unknown", None),
        ("dev/Cleo/x", "unknown", None),
    ],
)
def test_classify(branch, kind, into):
    assert devflow.classify(branch) == (kind, into)


def test_slug():
    assert devflow.slug("OpenWrt gateway: WireGuard + dnsmasq (*.lab.internal)") == (
        "openwrt-gateway-wireguard-dnsmasq-lab-internal"
    )
    assert devflow.slug("!!!") == "untitled"
    assert len(devflow.slug("word " * 40)) <= devflow.MAX_SLUG


def test_issue_branch_is_valid():
    name = devflow.issue_branch("Cleo", "request", "Podman services VM")
    assert name == "dev-Cleo/request/podman-services-vm"
    assert devflow.classify(name)[0] == "issue"
    with pytest.raises(ValueError):
        devflow.issue_branch("Cleo", "chore", "x")


def test_category_of():
    assert devflow.category_of(["bug", "phase-1"]) == "bug"
    with pytest.raises(ValueError):
        devflow.category_of(["bug", "feature"])
    with pytest.raises(ValueError):
        devflow.category_of([])


def test_versions_of_this_repository_agree():
    assert len(set(devflow.versions().values())) == 1


def test_versions_differ(tmp_path):
    (tmp_path / "src/seiaic-techlab/seiaic_techlab").mkdir(parents=True)
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github/bos.json").write_text('{"versioning": {"numbers": [0, 2, 0]}}')
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "setternet"\nversion = "0.2.0"\n')
    (tmp_path / "package.json").write_text(json.dumps({"version": "0.1.0"}))
    (tmp_path / "src/seiaic-techlab/seiaic_techlab/__init__.py").write_text('__version__ = "0.2.0"\n')
    found = devflow.versions(tmp_path)
    assert found[".github/bos.json"] == "0.2.0"
    assert found["package.json"] == "0.1.0"
    assert found["uv.lock"] is None
    assert found["Cargo.toml"] is None
    (tmp_path / "Cargo.toml").write_text('[package]\nname = "setternet"\nversion = "0.2.0"\n')
    assert devflow.versions(tmp_path)["Cargo.toml"] == "0.2.0"


def test_check_branch_base():
    assert devflow.check_branch("dev-Cleo/feature/x") is None
    assert devflow.check_branch("dev-Cleo/feature/x", "dev/Cleo") is None
    assert "not into development" in devflow.check_branch("dev-Cleo/feature/x", "development")
    assert devflow.check_branch("dev/Sarverott", "development") is None
    assert devflow.check_branch("development", "master") is None
    assert "breaks the rules" in devflow.check_branch("feature/x", "development")


def test_current_branch_in_a_pull_request(monkeypatch):
    monkeypatch.setenv("GITHUB_HEAD_REF", "dev-Cleo/bug/y")
    assert devflow.current_branch() == "dev-Cleo/bug/y"
