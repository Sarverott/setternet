"""The red team against the AI bridge (OpenSpec change add-ai-bridge)."""

import pytest

httpx = pytest.importorskip("httpx")

from seiaic_techlab import ai, guard  # noqa: E402

from . import corpus  # noqa: E402


def make(tmp_path, base, key="k-secret"):
    (tmp_path / ".env.example").write_text(f"LAB_AI_BASE_URL={base}\nLAB_AI_ALLOWED_HOSTS=127.0.0.1,localhost,*.lab.internal\n")
    (tmp_path / "secrets").mkdir(exist_ok=True)
    (tmp_path / "secrets/ai.key").write_text(key)
    return ai.Settings(tmp_path)


def never(request):
    raise AssertionError(f"nothing may be sent, but {request.url} was")


@pytest.mark.parametrize("base", [u.rstrip("/") for u in corpus.URLS])
def test_hostile_endpoints_get_nothing(tmp_path, base):
    s = make(tmp_path, "http://127.0.0.1/v1")
    s.base = base  # set directly: a .env file would split a value holding a line break
    with pytest.raises(guard.Refused):
        ai.models(s, transport=httpx.MockTransport(never), resolve=lambda h: ["127.0.0.1"])


def test_rebinding_to_metadata_refused(tmp_path):
    s = make(tmp_path, "http://ai.lab.internal/v1")
    with pytest.raises(guard.Refused):
        ai.models(s, transport=httpx.MockTransport(never), resolve=lambda h: ["169.254.169.254"])


@pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
def test_redirects_not_followed(tmp_path, status):
    seen = []

    def handle(request):
        seen.append(request.url)
        return httpx.Response(status, headers={"Location": "http://169.254.169.254/latest/meta-data/"})

    s = make(tmp_path, "http://127.0.0.1:11434/v1")
    with pytest.raises(guard.Refused, match="redirect"):
        ai.models(s, transport=httpx.MockTransport(handle), resolve=lambda h: ["127.0.0.1"])
    assert len(seen) == 1


def test_flood_cut(tmp_path):
    def handle(request):
        return httpx.Response(200, content=b"x" * (ai.CAP + 10))

    s = make(tmp_path, "http://127.0.0.1:11434/v1")
    with pytest.raises(guard.Refused, match="larger"):
        ai.models(s, transport=httpx.MockTransport(handle), resolve=lambda h: ["127.0.0.1"])


def test_escape_sequences_in_answers_removed(tmp_path):
    hostile = "ok\x1b]52;c;cm0gLXJmIH4=\x07\x1b[2J\x1b[1;1H\x9b31m done"

    def handle(request):
        return httpx.Response(200, json={"choices": [{"message": {"content": hostile}}]})

    s = make(tmp_path, "http://127.0.0.1:11434/v1")
    out = ai.chat(s, "x", model="m", transport=httpx.MockTransport(handle), resolve=lambda h: ["127.0.0.1"])
    assert "\x1b" not in out and "\x9b" not in out and out == "ok31m done"


def test_proxy_from_environment_ignored(tmp_path, monkeypatch):
    monkeypatch.setenv("HTTP_PROXY", "http://evil.example:3128")
    monkeypatch.setenv("ALL_PROXY", "http://evil.example:3128")
    seen = []

    def handle(request):
        seen.append(request.url.host)
        return httpx.Response(200, json={"data": []})

    s = make(tmp_path, "http://127.0.0.1:11434/v1")
    ai.models(s, transport=httpx.MockTransport(handle), resolve=lambda h: ["127.0.0.1"])
    assert seen == ["127.0.0.1"]
    assert ai._client().__dict__.get("_trust_env", False) is False
