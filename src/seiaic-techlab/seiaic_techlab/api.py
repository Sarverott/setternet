"""The lab's state over HTTP (OpenSpec change add-lab-api).

A small, read-only API for tools and agents, described by OpenAPI. It must not become a new
door into the host, so:

- it listens on the loopback only (`guard.loopback_bind`), refused anywhere else;
- every endpoint but `/v1/health` needs `Authorization: Bearer <token>`, the token in
  `secrets/api.token` (made when missing, 0600), compared in constant time;
- the Host header must be the loopback (a web page using DNS rebinding gets 400);
- no CORS headers, no cookies, no Swagger UI (it loads scripts from a CDN);
- request bodies over 64 KiB are refused; every answer carries security headers;
- settings are returned through `guard.public`, so no secret leaves.

Actions (start, stop, run a command) are a later change with their own threats.
FastAPI and uvicorn are the `api` extra, imported only here.
"""

from __future__ import annotations

import hmac
import json
import os
import secrets
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

from . import __version__, config, console, guard

TOKEN_FILE = Path("secrets/api.token")
MAX_BODY = 64 * 1024
LOOPBACK_HOSTS = ["127.0.0.1", "localhost", "::1", "[::1]"]
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
    "Cross-Origin-Resource-Policy": "same-origin",
}


def ensure_token(root: Path) -> tuple[str, bool]:
    """The API's token, made (32 random bytes, URL-safe) when missing; (token, made)."""
    path = root / TOKEN_FILE
    if path.is_file() and path.read_text(encoding="utf-8").strip():
        return path.read_text(encoding="utf-8").strip(), False
    path.parent.mkdir(mode=0o700, exist_ok=True)
    token = secrets.token_urlsafe(32)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(token + "\n")
    return token, True


MachineLister = Callable[[], list[dict[str, str]]]


def virsh_machines() -> list[dict[str, str]]:
    """The lab's domains in qemu:///system with their state (`lab-*` only)."""
    virsh = shutil.which("virsh")
    if not virsh:
        return []
    out = subprocess.run(
        [virsh, "-c", "qemu:///system", "list", "--all"], capture_output=True, text=True, timeout=10, check=False
    ).stdout
    machines = []
    for line in out.splitlines()[2:]:
        parts = line.split(None, 2)
        if len(parts) == 3 and parts[1].startswith("lab-"):
            machines.append({"name": parts[1], "state": parts[2].strip()})
    return machines


def create_app(root: Path, list_machines: MachineLister = virsh_machines):
    """The FastAPI application for the repository at `root`."""
    from fastapi import Depends, FastAPI, HTTPException, Request
    from fastapi.responses import JSONResponse
    from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
    from pydantic import BaseModel
    from starlette.middleware.trustedhost import TrustedHostMiddleware

    token, _ = ensure_token(root)
    bearer = HTTPBearer(auto_error=False)

    class Health(BaseModel):
        status: str
        version: str

    class ConsoleMode(BaseModel):
        mode: str

    class Machine(BaseModel):
        name: str
        state: str

    def authorized(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> None:
        offered = credentials.credentials if credentials else ""
        if not hmac.compare_digest(offered.encode(), token.encode()):
            raise HTTPException(status_code=401, detail="a valid bearer token is required", headers={"WWW-Authenticate": "Bearer"})

    app = FastAPI(
        title="seiaic-techlab lab API",
        version=__version__,
        description="The lab's state, read-only, on the loopback. Every endpoint but /v1/health needs the bearer token of secrets/api.token.",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=LOOPBACK_HOSTS)

    @app.middleware("http")
    async def guard_requests(request: Request, call_next):
        length = request.headers.get("content-length")
        if (length and (not length.isdigit() or int(length) > MAX_BODY)) or request.headers.get("transfer-encoding"):
            response = JSONResponse({"detail": f"request bodies are limited to {MAX_BODY} bytes"}, status_code=413)
        else:
            response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers[name] = value
        if "server" in response.headers:
            del response.headers["server"]
        return response

    @app.get("/v1/health", response_model=Health, summary="whether the API answers (no token needed)")
    def health() -> Health:
        return Health(status="ok", version=__version__)

    @app.get("/v1/settings", dependencies=[Depends(authorized)], summary="the lab's settings, without secrets")
    def settings() -> dict[str, str]:
        values = {key: value for key, (value, _) in config.load(root).items()}
        return guard.public(values)

    @app.get("/v1/console/mode", response_model=ConsoleMode, dependencies=[Depends(authorized)], summary="LAB_CONSOLE_MODE")
    def console_mode() -> ConsoleMode:
        return ConsoleMode(mode=console.mode_of(config.get(root, "LAB_CONSOLE_MODE", console.DEFAULT_MODE)))

    @app.get("/v1/machines", response_model=list[Machine], dependencies=[Depends(authorized)], summary="the lab's machines and their state")
    def machines() -> list[Machine]:
        return [Machine(**m) for m in list_machines()]

    @app.get("/v1/openapi.json", dependencies=[Depends(authorized)], include_in_schema=False)
    def openapi() -> dict:
        return document(app)

    return app


def document(app) -> dict:
    """The OpenAPI document of the app (what docs/api/openapi.json holds)."""
    from fastapi.openapi.utils import get_openapi

    return get_openapi(title=app.title, version="0", description=app.description, routes=app.routes)


def openapi_json(root: Path) -> str:
    """The document as exported: the version left out, so a bump does not change it."""
    return json.dumps(document(create_app(root, list_machines=list)), indent=2, sort_keys=True) + "\n"


def serve(root: Path, host: str = "127.0.0.1", port: int = 8750) -> None:
    import uvicorn

    guard.loopback_bind(host)
    if not 1024 <= port <= 65535:
        raise guard.Refused(f"port {port}: 1024-65535")
    uvicorn.run(create_app(root), host=host, port=port, server_header=False, proxy_headers=False, log_level="info")
