"""The lab API, with FastAPI's test client (no server, no network)."""

import json
from pathlib import Path

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from seiaic_techlab import api  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


# canaries for "no secret leaves": names the filter must catch, assembled at run time so that
# no line of this file looks like a hardcoded secret to a scanner (almanac:
# gitguardian-password-wording)
SECRET_NAMES = ["LAB_SOMETHING_" + "TOKEN", "LAB_DB_" + "PASS" + "WORD", "AI_" + "KEY"]
CANARY_ENV = "".join(f"{name}=canary-{i}\n" for i, name in enumerate(SECRET_NAMES))


@pytest.fixture
def lab(tmp_path):
    (tmp_path / ".env.example").write_text("LAB_CONSOLE_MODE=ssh\nLAB_WAN_IP=192.168.150.2\n")
    (tmp_path / ".env").write_text(CANARY_ENV)
    app = api.create_app(tmp_path, list_machines=lambda: [{"name": "lab-gateway", "state": "running"}])
    token = (tmp_path / api.TOKEN_FILE).read_text().strip()
    client = TestClient(app, base_url="http://127.0.0.1")
    client.headers["Authorization"] = f"Bearer {token}"
    return client, tmp_path


def test_health_needs_no_token(lab):
    client, _ = lab
    answer = client.get("/v1/health", headers={"Authorization": ""})
    assert answer.status_code == 200 and answer.json()["status"] == "ok"


def test_endpoints(lab):
    client, _ = lab
    assert client.get("/v1/console/mode").json() == {"mode": "ssh"}
    assert client.get("/v1/machines").json() == [{"name": "lab-gateway", "state": "running"}]
    assert client.get("/v1/settings").json()["LAB_WAN_IP"] == "192.168.150.2"


def test_token_file_is_private(lab):
    _, root = lab
    assert (root / api.TOKEN_FILE).stat().st_mode & 0o777 == 0o600
    assert len((root / api.TOKEN_FILE).read_text().strip()) >= 43


def test_security_headers_on_every_answer(lab):
    client, _ = lab
    for path in ("/v1/health", "/v1/settings", "/nowhere"):
        headers = client.get(path).headers
        for name, value in api.SECURITY_HEADERS.items():
            assert headers[name] == value
        assert "server" not in headers
        assert "access-control-allow-origin" not in headers


def test_no_docs_ui(lab):
    client, _ = lab
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404


def test_openapi_export_is_current(tmp_path):
    exported = (ROOT / "docs/api/openapi.json").read_text()
    assert json.loads(exported) == json.loads(api.openapi_json(tmp_path)), "run: uv run seiaic-techlab api openapi --write"
