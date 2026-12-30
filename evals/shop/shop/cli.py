"""Command line: builds the parser from the registry and runs one command."""

import argparse
import sys

from . import access, commands  # noqa: F401  (importing declares the commands)
from .app import Shop
from .errors import ShopError
from .registry import COMMANDS


def build_parser():
    parser = argparse.ArgumentParser(prog="shop", description="Order management.")
    parser.add_argument("--data", default="data", help="data folder (default: data)")
    parser.add_argument("--role", choices=access.ROLES, default="manager")
    parser.add_argument("--today", help="current day, YYYY-MM-DD")
    groups = parser.add_subparsers(dest="group", metavar="GROUP")
    groups.required = True
    actions = {}
    for (group, action), declared in sorted(COMMANDS.items()):
        if group not in actions:
            sub = groups.add_parser(group)
            actions[group] = sub.add_subparsers(dest="action", metavar="ACTION")
            actions[group].required = True
        leaf = actions[group].add_parser(action, help=declared.help, description=declared.help)
        for flags, options in declared.arguments:
            leaf.add_argument(*flags, **options)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        access.require(args.role, "{}.{}".format(args.group, args.action))
        shop = Shop(args.data, args.today)
        output = COMMANDS[(args.group, args.action)].handler(shop, args)
    except ShopError as error:
        print("error: {}".format(error), file=sys.stderr)
        return error.exit_code
    if output:
        sys.stdout.write(output if output.endswith("\n") else output + "\n")
    return 0
