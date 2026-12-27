"""Command-line argument parsing (driving adapter) for the repo Python port."""

from __future__ import annotations

from dataclasses import dataclass
import argparse

from repo_py.domain.services import parse_issue_number


@dataclass(slots=True)
class CommandLine:
    """Parsed representation of command-line arguments.

    Attributes:
        actions_flag: True when the ``-a``/``--actions`` flag was supplied,
            indicating the user wants to navigate to the actions page.
        issue_flag: True when an issue number or ``-i``/``--issue`` was supplied.
        issue_number: Numeric identifier from either form, or 0 for branch lookup
            when the issues page was requested without a number.
        path: Filesystem path to the local git repository (defaults to the
            current working directory).
    """

    issue_flag: bool = False
    issue_number: int = 0
    path: str = "."
    actions_flag: bool = False


def parse_command_line(argv: list[str] | None = None) -> CommandLine:
    """Parse CLI arguments into a typed command object.

    Builds an :mod:`argparse` parser for the ``repo`` program and converts
    its output into a :class:`CommandLine` dataclass instance.

    Args:
        argv: Argument list to parse.  When ``None``, ``sys.argv[1:]`` is
            used (the standard :mod:`argparse` default).

    Returns:
        A :class:`CommandLine` instance populated with the parsed values.
    """
    parser = argparse.ArgumentParser(
        prog="repo",
        description="Launches a browser window for a page of the git remote repository.",
    )
    parser.add_argument(
        "issue",
        nargs="?",
        default="",
        help=(
            "Open an issue by number. Accepts values like '35', '#35', "
            "'issue#35', or 'defect#35-rename'."
        ),
    )
    page_group = parser.add_mutually_exclusive_group()
    page_group.add_argument(
        "-a",
        "--actions",
        action="store_true",
        dest="actions_flag",
        help="Display the repository actions page.",
    )
    page_group.add_argument(
        "-i",
        "--issue",
        nargs="?",
        const="",
        dest="issue_option",
        metavar="ISSUE",
        help="Open an issue, or use the branch number or issues page if omitted.",
    )
    parser.add_argument(
        "-p",
        "--path",
        default=".",
        help='Path to local repository (Default=".")',
    )

    args = parser.parse_args(argv)
    if args.issue_option and args.issue:
        parser.error("provide only one issue number")
    issue_number = parse_issue_number(args.issue_option or args.issue)
    if args.actions_flag and issue_number:
        parser.error("cannot combine --actions with an issue number")

    return CommandLine(
        actions_flag=args.actions_flag,
        issue_flag=args.issue_option is not None or issue_number != 0,
        issue_number=issue_number,
        path=args.path,
    )
