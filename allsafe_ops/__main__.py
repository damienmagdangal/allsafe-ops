import argparse
import asyncio
import getpass
import sys

from .db import add_user, migrate, transaction


def main():
    parser = argparse.ArgumentParser(prog="python -m allsafe_ops")
    cmds = parser.add_subparsers(dest="command", required=True)
    cmds.add_parser("init")
    user = cmds.add_parser("add-user")
    user.add_argument("name")
    user.add_argument(
        "--role",
        choices=["Administrator", "Learner", "Simulated L2 support"],
        default="Learner",
    )
    web = cmds.add_parser("serve")
    web.add_argument("--port", type=int, default=8000)
    web.add_argument("--host", default="127.0.0.1")
    cmds.add_parser("worker")
    for name in ("backup", "restore"):
        cmd = cmds.add_parser(name)
        cmd.add_argument("archive")
    args = parser.parse_args()
    if args.command == "restore":
        from .recovery import restore

        restore(args.archive, getpass.getpass("Backup passphrase: "))
        return
    migrate()
    if args.command in ("init", "add-user"):
        if args.command == "init":
            with transaction() as db:
                if db.execute(
                    "SELECT 1 FROM users WHERE role='Administrator'"
                ).fetchone():
                    print("Database ready. Administrator account exists.")
                    return
            args.name = input("Administrator username [admin]: ").strip() or "admin"
            args.role = "Administrator"
        password = getpass.getpass("New account password: ")
        if password != getpass.getpass("Repeat password: "):
            sys.exit("Passwords differ.")
        add_user(args.name, password, args.role)
        print("Account created.")
    elif args.command == "serve":
        import uvicorn

        uvicorn.run(
            "allsafe_ops.api:app",
            host=args.host,
            port=args.port,
            proxy_headers=False,
            ws_max_size=32768,
        )
    elif args.command == "worker":
        from .worker import run

        asyncio.run(run())
    elif args.command == "backup":
        from .recovery import backup

        password = getpass.getpass("New backup passphrase: ")
        if password != getpass.getpass("Repeat passphrase: "):
            sys.exit("Passphrases differ.")
        backup(args.archive, password)


if __name__ == "__main__":
    main()
