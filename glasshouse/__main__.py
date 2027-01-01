"""Command line.

    python -m glasshouse serve breakable
    python -m glasshouse serve fixed --port 5002
    python -m glasshouse attack http://127.0.0.1:5001 --leaked-db instance/breakable.db
"""

import argparse
import ipaddress
import os
import sys
from pathlib import Path

from .app import BUILDS, create_app


def is_loopback(host):
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host == "localhost"


def serve(args):
    in_container = os.environ.get("GLASSHOUSE_IN_CONTAINER") == "1"
    if args.build == "breakable" and not is_loopback(args.host) and not in_container:
        sys.exit("The breakable build only runs on 127.0.0.1. Anyone who can reach it can read "
                 "files on this computer.")
    port = args.port or (5001 if args.build == "breakable" else 5002)
    app = create_app(args.build, args.instance)
    print(f"Glasshouse, {args.build} build: http://{args.host}:{port}  (Ctrl+C stops it)")
    app.run(host=args.host, port=port, threaded=True)


def attack(args):
    from .attacks import run_all
    results = run_all(args.target, args.leaked_db, only=args.only)
    worked = sum(r.worked is True for r in results)
    width = max(len(r.weakness.title) for r in results)
    for r in results:
        mark = {True: "BROKEN", False: "held", None: "skipped"}[r.worked]
        print(f"{r.weakness.id}  {r.weakness.title:<{width}}  {mark:<7}  {r.evidence}")
    print(f"\n{worked} of {len(results)} attacks worked against {args.target}")
    return 1 if worked else 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="glasshouse", description="A plant shop, built twice.")
    commands = parser.add_subparsers(required=True)

    p = commands.add_parser("serve", help="open the shop")
    p.add_argument("build", choices=BUILDS)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int)
    p.add_argument("--instance", type=Path, default=Path("instance"))
    p.set_defaults(run=serve)

    p = commands.add_parser("attack", help="run the attacks against an open shop")
    p.add_argument("target", help="for example http://127.0.0.1:5001")
    p.add_argument("--leaked-db", type=Path, help="a copy of the database, for GH-13")
    p.add_argument("--only", nargs="*", metavar="GH-01", help="run just these")
    p.set_defaults(run=attack)

    args = parser.parse_args(argv)
    return args.run(args) or 0


if __name__ == "__main__":
    sys.exit(main())
