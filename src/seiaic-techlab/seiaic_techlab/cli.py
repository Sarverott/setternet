"""The command `seiaic-techlab`: the lab's settings and its consoles.

  seiaic-techlab config [show]          every setting, its value and where it came from
  seiaic-techlab config get <KEY>       one setting's value
  seiaic-techlab config init            .env made from .env.example when it is missing
  seiaic-techlab config stamp <file>    the effective settings into <file>, when they changed
  seiaic-techlab console mode           LAB_CONSOLE_MODE, checked (ssh, password or bastion)
  seiaic-techlab console password       secrets/console-root.password made when missing (--show prints it)
  seiaic-techlab console connect <guest>   open a machine's console (gateway, client)
  seiaic-techlab build openwrt <role> --into <dir>   an OpenWrt image's first-boot files, values checked
  seiaic-techlab build debian-source    the services VM's base image: its URL and SHA-512, checked
  seiaic-techlab build debian-seed --into <dir>   the services VM's cloud-init seed, values checked
  seiaic-techlab logs pull              the lab's logs from lab-bastion into data/logs-cache/<machine>/
  seiaic-techlab build alpine-source    the bastion's base image: its URL and SHA-512, checked
  seiaic-techlab build bastion-seed --into <dir>  the bastion's cloud-init seed, values checked
  seiaic-techlab ssh run <machine> -- <argv...>   a command on a lab machine (host key pinned)
  seiaic-techlab ssh trust|forget|fingerprint <machine>   the machine's pinned host key
  seiaic-techlab api serve [--port N]   the lab API on 127.0.0.1 (its token is in secrets/api.token)
  seiaic-techlab api token [--show]     the API's token made when missing
  seiaic-techlab api openapi [--write]  the OpenAPI document (--write: docs/api/openapi.json)
  seiaic-techlab containers ps|run|stop|rm [--on <machine>]   containers through Podman, checked
  seiaic-techlab ai models | ai chat [--model M] <prompt...>   an OpenAI-compatible endpoint (Ollama, LiteLLM)
  seiaic-techlab mcp serve              the lab's tools for AI agents over MCP (stdio; read-only by default)
  seiaic-techlab android info|shell <host[:port]> [-- argv...]   Android over ADB/TCP (private addresses only)
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__, builders, config, console


def _mode(root: Path) -> str:
    return console.mode_of(config.get(root, "LAB_CONSOLE_MODE", console.DEFAULT_MODE))


def _length(root: Path) -> int:
    return int(config.get(root, "LAB_CONSOLE_PASSWORD_LENGTH", str(console.MIN_LENGTH)))


def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="seiaic-techlab", description="the Python control of the lab")
    parser.add_argument("--version", action="version", version=f"seiaic-techlab {__version__}")
    parser.add_argument("--root", type=Path, help="the repository's root (found from here by default)")
    groups = parser.add_subparsers(dest="group", required=True)

    cfg = groups.add_parser("config", help="the settings: .env.example, .env, the shell")
    cfg_cmd = cfg.add_subparsers(dest="command")
    cfg_cmd.add_parser("show")
    cfg_get = cfg_cmd.add_parser("get")
    cfg_get.add_argument("key")
    cfg_cmd.add_parser("init")
    cfg_stamp = cfg_cmd.add_parser("stamp")
    cfg_stamp.add_argument("path", type=Path)

    con = groups.add_parser("console", help="the serial consoles of the lab's machines")
    con_cmd = con.add_subparsers(dest="command", required=True)
    con_cmd.add_parser("mode")
    con_pw = con_cmd.add_parser("password")
    con_pw.add_argument("--show", action="store_true", help="print the password itself")
    con_go = con_cmd.add_parser("connect")
    con_go.add_argument("guest", choices=sorted(console.GUESTS))

    build = groups.add_parser("build", help="the files the image builders bake in, every value checked")
    build_cmd = build.add_subparsers(dest="command", required=True)
    build_owrt = build_cmd.add_parser("openwrt")
    build_owrt.add_argument("role", choices=builders.ROLES)
    build_owrt.add_argument("--into", type=Path, required=True, help="the Image Builder's files/ directory")
    build_cmd.add_parser("debian-source")
    build_seed = build_cmd.add_parser("debian-seed")
    build_seed.add_argument("--into", type=Path, required=True, help="the seed's directory")
    build_cmd.add_parser("alpine-source")
    build_bseed = build_cmd.add_parser("bastion-seed")
    build_bseed.add_argument("--into", type=Path, required=True, help="the seed's directory")

    logs_ = groups.add_parser("logs", help="the lab's logs, kept by lab-bastion")
    logs_cmd = logs_.add_subparsers(dest="command", required=True)
    logs_cmd.add_parser("pull")

    ssh = groups.add_parser("ssh", help="commands on the lab's machines (paramiko, the ssh extra)")
    ssh_cmd = ssh.add_subparsers(dest="command", required=True)
    ssh_run = ssh_cmd.add_parser("run")
    ssh_run.add_argument("machine")
    ssh_run.add_argument("--timeout", type=float, default=30.0)
    ssh_run.add_argument("args", nargs=argparse.REMAINDER, help="-- then the command and its arguments")
    for name in ("trust", "forget", "fingerprint"):
        ssh_cmd.add_parser(name).add_argument("machine")

    api = groups.add_parser("api", help="the lab API (FastAPI, the api extra)")
    api_cmd = api.add_subparsers(dest="command", required=True)
    api_serve = api_cmd.add_parser("serve")
    api_serve.add_argument("--host", default="127.0.0.1")
    api_serve.add_argument("--port", type=int, default=8750)
    api_cmd.add_parser("token").add_argument("--show", action="store_true")
    api_cmd.add_parser("openapi").add_argument("--write", action="store_true")

    con2 = groups.add_parser("containers", help="containers through Podman (or docker), every option checked")
    con2.add_argument("--on", metavar="MACHINE", help="run on a lab machine through seiaic-techlab ssh")
    con2_cmd = con2.add_subparsers(dest="command", required=True)
    con2_cmd.add_parser("ps")
    c_run = con2_cmd.add_parser("run")
    c_run.add_argument("name")
    c_run.add_argument("image")
    c_run.add_argument("-p", "--publish", action="append", default=[], help="<host ip>:<host port>:<container port>")
    c_run.add_argument("-v", "--volume", action="append", default=[], help="<path below LAB_CONTAINER_DATA>:<container path>[:ro|rw]")
    c_run.add_argument("-e", "--env", action="append", default=[], help="NAME=value")
    c_run.add_argument("--memory", default="512m")
    c_run.add_argument("--writable", action="store_true", help="a writable root filesystem (read-only by default)")
    c_run.add_argument("--dry-run", action="store_true", help="print the argument list, run nothing")
    c_run.add_argument("cmd", nargs="*", help="the container's command, after --")
    for name in ("stop", "rm"):
        con2_cmd.add_parser(name).add_argument("name")

    ai = groups.add_parser("ai", help="the AI bridge (Ollama, LiteLLM; the ai extra)")
    ai_cmd = ai.add_subparsers(dest="command", required=True)
    ai_cmd.add_parser("models")
    ai_chat = ai_cmd.add_parser("chat")
    ai_chat.add_argument("--model", default="")
    ai_chat.add_argument("--system", default="")
    ai_chat.add_argument("prompt", nargs="*", help="the prompt; read from standard input when empty")

    mcp = groups.add_parser("mcp", help="the lab's tools for AI agents (MCP over stdio; the mcp extra)")
    mcp.add_subparsers(dest="command", required=True).add_parser("serve")

    android = groups.add_parser("android", help="Android devices over ADB/TCP (adb-shell; the android extra)")
    android_cmd = android.add_subparsers(dest="command", required=True)
    android_cmd.add_parser("info").add_argument("device", help="host[:port], loopback or private")
    android_sh = android_cmd.add_parser("shell")
    android_sh.add_argument("device")
    android_sh.add_argument("cmd", nargs="+", help="the command, after --")
    android_cmd.add_parser("key")

    args = parser.parse_args(argv)
    root = (args.root or config.find_root()).resolve()

    if args.group == "config":
        if args.command == "get":
            print(config.get(root, args.key))
        elif args.command == "stamp":
            config.stamp(root, args.path)
        elif args.command == "init":
            made = config.init(root)
            print(f"{'made' if made else 'kept'} {root / config.LOCAL}", file=sys.stderr)
        else:
            for key, (value, where) in sorted(config.load(root).items()):
                print(f"{key}={value}    # {where}")
        return 0

    if args.group == "build" and args.command == "debian-source":
        source = builders.debian_source(root)
        print(source.url, source.sha512)
        return 0
    if args.group == "build" and args.command == "debian-seed":
        for path in builders.write(builders.seed(root), args.into):
            print(path.relative_to(args.into), file=sys.stderr)
        return 0
    if args.group == "build" and args.command == "alpine-source":
        source = builders.alpine_source(root)
        print(source.url, source.sha512)
        return 0
    if args.group == "build" and args.command == "bastion-seed":
        for path in builders.write(builders.bastion_seed(root), args.into):
            print(path.relative_to(args.into), file=sys.stderr)
        return 0
    if args.group == "build":
        digest = None
        if _mode(root) in console.WITH_PASSWORD:
            password, made = console.ensure_password(root, _length(root))
            if made:
                print(f"made {console.PASSWORD_FILE}", file=sys.stderr)
            digest = console.shadow_hash(password)
        for path in builders.write(builders.files(root, args.role, digest=digest), args.into):
            print(path.relative_to(args.into), file=sys.stderr)
        return 0
    if args.group == "ssh":
        return _ssh(root, args)
    if args.group == "logs":
        from . import logs

        pulled = logs.pull(root)
        for path in pulled.written:
            print(path.relative_to(root), file=sys.stderr)
        for name in pulled.skipped:
            print(f"skipped {name!r}: not <address>/<date>.log of virbr-lab", file=sys.stderr)
        print(f"{len(pulled.written)} files in {logs.CACHE}", file=sys.stderr)
        return 0
    if args.group == "api":
        return _api(root, args)
    if args.group == "containers":
        return _containers(root, args)
    if args.group == "android":
        from . import android as bridge

        if args.command == "key":
            path, made = bridge.ensure_key(root)
            print(f"{'made' if made else 'kept'} {path.relative_to(root)}; the device asks once to allow it")
        elif args.command == "info":
            for prop, value in bridge.info(root, args.device).items():
                print(f"{prop}: {value}")
        else:
            print(bridge.shell(root, args.device, args.cmd))
        return 0
    if args.group == "mcp":
        from . import mcp_server

        mcp_server.serve(root)
        return 0
    if args.group == "ai":
        from . import ai as bridge

        settings = bridge.Settings(root)
        if args.command == "models":
            print("\n".join(bridge.models(settings)))
        else:
            prompt = " ".join(args.prompt) or sys.stdin.read()
            print(bridge.chat(settings, prompt, model=args.model, system=args.system))
        return 0

    mode = _mode(root)
    if args.command == "mode":
        print(mode)
    elif args.command == "password":
        password, made = console.ensure_password(root, _length(root))
        print(f"{'made' if made else 'kept'} {console.PASSWORD_FILE}", file=sys.stderr)
        if mode not in console.WITH_PASSWORD:
            print(f"(LAB_CONSOLE_MODE={mode}: the consoles do not ask for it)", file=sys.stderr)
        if args.show:
            print(password)
    elif args.command == "connect":
        command = console.connect_command(mode, args.guest)
        if mode in console.WITH_PASSWORD:
            print(f"root's password is in {console.PASSWORD_FILE}; leave with Ctrl-]", file=sys.stderr)
        else:
            print("leave with Ctrl-]", file=sys.stderr)
        os.execvp(command[0], command)
    return 0


def _ssh(root: Path, args: argparse.Namespace) -> int:
    from . import remote

    if args.command == "run":
        command = args.args[1:] if args.args[:1] == ["--"] else args.args
        result = remote.run(root, args.machine, command, timeout=args.timeout)
        sys.stdout.buffer.write(result.stdout)
        sys.stderr.buffer.write(result.stderr)
        if result.truncated:
            print(f"seiaic-techlab: output cut at {remote.DEFAULT_CAP} bytes", file=sys.stderr)
            return 3
        return result.exit_status
    if args.command == "trust":
        fp, new = remote.trust(root, args.machine)
        print(f"{'pinned' if new else 'already pinned'} {args.machine}: {fp}")
    elif args.command == "forget":
        print(f"{'forgot' if remote.forget(root, args.machine) else 'nothing pinned for'} {args.machine}")
    else:
        for line in remote.pinned(root, args.machine) or ["nothing pinned"]:
            print(f"{args.machine}: {line}")
    return 0


def _api(root: Path, args: argparse.Namespace) -> int:
    from . import api

    if args.command == "serve":
        api.serve(root, args.host, args.port)
    elif args.command == "token":
        token, made = api.ensure_token(root)
        print(f"{'made' if made else 'kept'} {api.TOKEN_FILE}", file=sys.stderr)
        if args.show:
            print(token)
    else:
        text = api.openapi_json(root)
        if args.write:
            target = root / "docs/api/openapi.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            print(f"wrote {target.relative_to(root)}", file=sys.stderr)
        else:
            sys.stdout.write(text)
    return 0


def _containers(root: Path, args: argparse.Namespace) -> int:
    import shlex

    from . import containers

    engine, data, registries = containers.settings(root)
    execute = containers.remote_executor(root, args.on) if args.on else containers.local_executor
    if args.command == "ps":
        result = execute(containers.ps_argv(engine))
        for row in containers.parse_ps(result.stdout):
            print(f"{row['name']:24} {row['state']:10} {row['image']}")
        return result.returncode
    if args.command == "run":
        env = {}
        for item in args.env:
            key, sep, value = item.partition("=")
            if not sep:
                raise guard_refused(f"environment {item!r:.40}: NAME=value")
            env[key] = value
        command = args.cmd
        spec = containers.RunSpec(
            name=args.name, image=args.image, command=command, env=env, ports=args.publish,
            volumes=args.volume, read_only=not args.writable, memory=args.memory,
        )
        argv = containers.run_argv(spec, engine, data, registries)
        if args.dry_run:
            print(shlex.join(argv))
            return 0
    else:
        argv = containers.simple_argv(engine, args.command, args.name)
    result = execute(argv)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    return result.returncode


def guard_refused(message: str) -> Exception:
    from .guard import Refused

    return Refused(message)


def main() -> None:
    try:
        sys.exit(run())
    except (ValueError, KeyError, FileNotFoundError, RuntimeError) as error:
        print(f"seiaic-techlab: {error}", file=sys.stderr)
        sys.exit(2)
