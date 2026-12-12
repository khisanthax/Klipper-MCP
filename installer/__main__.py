"""Manage selected client registrations without a graphical session if desired."""

import argparse
from dataclasses import replace
from pathlib import Path

from .clients import configure, custom, discover, runtime


def main():
    clients = {c.key: c for c in discover()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "operation", choices=["gui", "list", "register", "update", "remove"], nargs="?", default="gui"
    )
    parser.add_argument("--clients", choices=[*clients, "other"], nargs="+")
    parser.add_argument("--profiles", type=Path)
    parser.add_argument("--config", type=Path, help="Override the settings path for one selected client")
    args = parser.parse_args()
    if args.config:
        if args.operation == "gui":
            clients["other"] = custom(args.config)
        elif not args.clients or len(args.clients) != 1:
            parser.error("--config requires exactly one client")
        elif args.clients == ["other"]:
            clients["other"] = custom(args.config)
        else:
            key = args.clients[0]
            clients[key] = replace(clients[key], path=args.config)
    run = runtime(args.profiles, clients.values())
    if args.operation == "gui":
        from .gui import launch

        return launch(list(clients.values()), run)
    if args.clients and "other" in args.clients and "other" not in clients:
        parser.error("other requires --config")
    targets = [clients[k] for k in dict.fromkeys(args.clients or clients)]
    if args.operation == "list":
        for c in targets:
            print(
                c.key,
                "detected" if c.detected else "settings found" if c.path.exists() else "not detected",
                c.status(run),
                c.path,
                sep=" | ",
            )
        return 0
    if not args.clients:
        parser.error("Select at least one client with --clients")
    results, errors = configure(targets, run, args.operation)
    for key, value in {**results, **errors}.items():
        print(key, value)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
