"""Tests for CLI parsing behavior."""

import pytest

from repo_py.adapters.inbound.cli import parse_command_line
from repo_py.domain.services import parse_issue_number


@pytest.mark.parametrize(
    ("value", "want"),
    [
        ("", 0),
        ("bogus", 0),
        ("3", 3),
        ("35", 35),
        ("#35", 35),
        ("issue#17", 17),
        ("defect#35-rename", 35),
        ("1 2 3", 1),
    ],
)
def test_parse_issue_number(value: str, want: int) -> None:
    assert parse_issue_number(value) == want


@pytest.mark.parametrize("option", ["-a", "--actions"])
def test_parse_actions_flag(option: str) -> None:
    command = parse_command_line([option])

    assert command.actions_flag is True
    assert command.issue_flag is False


@pytest.mark.parametrize(
    "argv",
    [["35"], ["#35"], ["-i", "issue#35"], ["--issue", "defect#35-rename"], ["--issue=35"]],
)
def test_issue_arguments_select_the_same_page(argv: list[str]) -> None:
    command = parse_command_line(argv)

    assert command.issue_flag is True
    assert command.issue_number == 35


@pytest.mark.parametrize("option", ["-i", "--issue"])
def test_issue_without_number_keeps_branch_lookup(option: str) -> None:
    command = parse_command_line([option, "--path", "project"])

    assert command.issue_flag is True
    assert command.issue_number == 0
    assert command.path == "project"


def test_no_arguments_select_repository() -> None:
    assert parse_command_line([]).issue_flag is False


@pytest.mark.parametrize("argv", [["--actions", "35"], ["--issue", "35", "36"]])
def test_conflicting_page_arguments(argv: list[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        parse_command_line(argv)
    assert exc.value.code == 2
