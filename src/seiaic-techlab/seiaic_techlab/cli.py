"""The command `seiaic-techlab`: the lab's settings and its consoles.

  seiaic-techlab config [show]          every setting, its value and where it came from
  seiaic-techlab config get <KEY>       one setting's value
  seiaic-techlab config init            .env made from .env.example when it is missing
  seiaic-techlab config stamp <file>    the effective settings into <file>, when they changed
  seiaic-techlab console mode           LAB_CONSOLE_MODE, checked (ssh or password)
  seiaic-techlab console first-boot     the uci-defaults lines of the console (build.sh uses them)
  seiaic-techlab console password       secrets/console-root.password made when missing (--show prints it)
  seiaic-techlab console connect <guest>   open a machine's console (gateway, client)
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__, config, console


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
    con_cmd.add_parser("first-boot")
    con_pw = con_cmd.add_parser("password")
    con_pw.add_argument("--show", action="store_true", help="print the password itself")
    con_go = con_cmd.add_parser("connect")
    con_go.add_argument("guest", choices=sorted(console.GUESTS))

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

    mode = _mode(root)
    if args.command == "mode":
        print(mode)
    elif args.command == "first-boot":
        digest = None
        if mode == "password":
            password, made = console.ensure_password(root, _length(root))
            if made:
                print(f"made {console.PASSWORD_FILE}", file=sys.stderr)
            digest = console.shadow_hash(password)
        print(console.first_boot(mode, digest))
    elif args.command == "password":
        password, made = console.ensure_password(root, _length(root))
        print(f"{'made' if made else 'kept'} {console.PASSWORD_FILE}", file=sys.stderr)
        if mode != "password":
            print(f"(LAB_CONSOLE_MODE={mode}: the consoles do not ask for it)", file=sys.stderr)
        if args.show:
            print(password)
    elif args.command == "connect":
        command = console.connect_command(mode, args.guest)
        if mode == "password":
            print(f"root's password is in {console.PASSWORD_FILE}; leave with Ctrl-]", file=sys.stderr)
        else:
            print("leave with Ctrl-]", file=sys.stderr)
        os.execvp(command[0], command)
    return 0


def main() -> None:
    try:
        sys.exit(run())
    except (ValueError, KeyError, FileNotFoundError, RuntimeError) as error:
        print(f"seiaic-techlab: {error}", file=sys.stderr)
        sys.exit(2)
