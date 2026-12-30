"""The commands of the command line, declared where they are written."""

import collections

Command = collections.namedtuple("Command", "group action help arguments handler")

COMMANDS = {}


def argument(*flags, **options):
    """The arguments of argparse's add_argument, kept for later."""
    return flags, options


def command(group, action, help, arguments=()):
    """Declares `shop <group> <action>`. The handler takes (shop, args)."""

    def register(handler):
        key = (group, action)
        if key in COMMANDS:
            raise ValueError("command declared twice: {} {}".format(group, action))
        COMMANDS[key] = Command(group, action, help, tuple(arguments), handler)
        return handler

    return register
