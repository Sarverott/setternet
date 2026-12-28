"""The AI bridge against a fake endpoint (httpx.MockTransport, no network)."""

import json

import pytest

httpx = pytest.importorskip("httpx")

from seiaic_techlab import ai  # noqa: E402

LOCAL = lambda host: ["127.0.0.1"]  # noqa: E731


def settings(tmp_path, base="http://127.0.0.1:11434/v1", key=""):
    (tmp_path / ".env.example").write_text(f"LAB_AI_BASE_URL={base}\nLAB_AI_ALLOWED_HOSTS=127.0.0.1,*.lab.internal\nLAB_AI_MODEL=tiny\n")
    if key:
        (tmp_path / "secrets").mkdir()
        (tmp_path / "secrets/ai.key").write_text(key)
    return ai.Settings(tmp_path)


def endpoint(seen):
    def handle(request):
        seen.append(request)
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json={"data": [{"id": "tiny"}, {"id": "big"}]})
        body = json.loads(request.content)
        return httpx.Response(200, json={"choices": [{"message": {"content": f"echo: {body['messages'][-1]['content']}"}}]})

    return httpx.MockTransport(handle)


def test_models_and_chat(tmp_path):
    seen = []
    s = settings(tmp_path)
    assert ai.models(s, transport=endpoint(seen), resolve=LOCAL) == ["big", "tiny"]
    assert ai.chat(s, "hi", transport=endpoint(seen), resolve=LOCAL) == "echo: hi"
    assert json.loads(seen[-1].content)["model"] == "tiny"
    assert "authorization" not in seen[-1].headers


def test_key_sent_to_allowed_host(tmp_path):
    seen = []
    s = settings(tmp_path, key="k-123")
    ai.models(s, transport=endpoint(seen), resolve=LOCAL)
    assert seen[-1].headers["authorization"] == "Bearer k-123"


def test_printable_strips_escapes():
    assert ai.printable("a\x1b[31mred\x1b[0m b\x1b]0;title\x07c\nd\te\x07") == "ared bc\nd\te"


def test_no_models_is_an_empty_list(tmp_path):
    # Ollama with no model answers {"object": "list", "data": null}
    transport = httpx.MockTransport(lambda r: httpx.Response(200, json={"object": "list", "data": None}))
    assert ai.models(settings(tmp_path), transport=transport, resolve=LOCAL) == []
