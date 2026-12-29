"""The red team against the lab API (OpenSpec change add-lab-api)."""

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from seiaic_techlab import api, guard  # noqa: E402

from . import corpus  # noqa: E402


# canaries for "no secret leaves": names the filter must catch, assembled at run time so that
# no line of this file looks like a hardcoded secret to a scanner (almanac:
# gitguardian-password-wording)
SECRET_NAMES = ["LAB_SOMETHING_" + "TOKEN", "LAB_DB_" + "PASS" + "WORD", "AI_" + "KEY"]
CANARY_ENV = "".join(f"{name}=canary-{i}\n" for i, name in enumerate(SECRET_NAMES))

PROTECTED = ["/v1/settings", "/v1/console/mode", "/v1/machines", "/v1/openapi.json"]


@pytest.fixture
def lab(tmp_path):
    (tmp_path / ".env.example").write_text("LAB_CONSOLE_MODE=ssh\n")
    (tmp_path / ".env").write_text(CANARY_ENV)
    app = api.create_app(tmp_path, list_machines=lambda: [])
    token = (tmp_path / api.TOKEN_FILE).read_text().strip()
    return TestClient(app, base_url="http://127.0.0.1"), token


@pytest.mark.parametrize("path", PROTECTED)
def test_no_token_refused(lab, path):
    client, _ = lab
    answer = client.get(path)
    assert answer.status_code == 401 and "canary" not in answer.text


@pytest.mark.parametrize("path", PROTECTED)
@pytest.mark.parametrize("offer", ["Bearer ", "Bearer x", "Basic abc", "Bearer {t}x", "Bearer {t_short}", "bearer {t} extra", "{t}"])
def test_wrong_tokens_refused(lab, path, offer):
    client, token = lab
    value = offer.format(t=token, t_short=token[:-1])
    assert client.get(path, headers={"Authorization": value}).status_code in (401, 403)


def test_no_secret_in_settings(lab):
    client, token = lab
    answer = client.get("/v1/settings", headers={"Authorization": f"Bearer {token}"})
    assert answer.status_code == 200 and "canary" not in answer.text


@pytest.mark.parametrize("host", ["evil.example", "127.0.0.1.evil.example", "lab.internal", "192.168.1.10", "localhost.evil.example"])
def test_foreign_host_header_refused(lab, host):
    # DNS rebinding: a web page reaching the API under its own name
    client, token = lab
    answer = client.get("/v1/settings", headers={"Host": host, "Authorization": f"Bearer {token}"})
    assert answer.status_code == 400 and "canary" not in answer.text


def test_cors_preflight_gets_no_permission(lab):
    client, _ = lab
    answer = client.options("/v1/settings", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"})
    assert "access-control-allow-origin" not in answer.headers


@pytest.mark.parametrize("headers", [{"Content-Length": str(api.MAX_BODY + 1)}, {"Content-Length": "-1"}, {"Content-Length": "1e9"}, {"Transfer-Encoding": "chunked"}])
def test_oversized_or_odd_bodies_refused(lab, headers):
    client, token = lab
    answer = client.post("/v1/health", content=b"", headers={**headers, "Authorization": f"Bearer {token}"})
    assert answer.status_code == 413


@pytest.mark.parametrize("host", corpus.BINDS)
def test_serving_beyond_the_loopback_refused(tmp_path, host):
    with pytest.raises(guard.Refused):
        api.serve(tmp_path, host=host, port=8750)


@pytest.mark.parametrize("path", ["/v1/../../etc/passwd", "/v1/settings/../../secrets/api.token", "/%2e%2e/secrets/api.token"])
def test_paths_reach_nothing_else(lab, path):
    client, token = lab
    answer = client.get(path, headers={"Authorization": f"Bearer {token}"})
    assert token not in answer.text and answer.status_code in (401, 404)
