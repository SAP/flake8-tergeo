"""Tests for _flake8_tergeo.checks.ast_comprehension."""

from __future__ import annotations

import sys
from functools import partial

import pytest

from _flake8_tergeo import Issue
from tests.conftest import Flake8RunnerFixture

_FTP153 = partial(Issue, issue_number="FTP153")


def FTP153(  # pylint: disable=invalid-name
    *, line: int, column: int, replacement: str
) -> Issue:
    return _FTP153(
        line=line,
        column=column,
        message=f"Use unpacking in comprehensions instead: {replacement}.",
    )


@pytest.mark.parametrize("opening,closing", [("[", "]"), ("{", "}"), ("(", ")")])
@pytest.mark.parametrize(
    "python_version,find_by_version",
    [("3.11.0", False), ("3.14.0", False), ("3.15.0", True), ("3.16.0", True)],
)
def test_ftp153(
    runner: Flake8RunnerFixture,
    opening: str,
    closing: str,
    python_version: str,
    find_by_version: bool,
) -> None:
    results = runner(
        filename="ftp153.txt",
        issue_number="FTP153",
        args=("--ftp-python-version", python_version),
        open=opening,
        close=closing,
    )
    replacements = [
        (20, 1, "*group for group in groups"),
        (21, 1, "*group for group in groups if group"),
        (22, 1, "*group for group in groups if group if keep(group)"),
        (23, 1, "*group for batch in batches for group in batch"),
        (24, 1, "*group for batch in batches if batch for group in batch if group"),
        (25, 1, "*transform(group) for group in groups"),
        (26, 1, "*group for name, group in pairs"),
        (27, 1, "*(group if group else fallback) for group in groups"),
        (30, 1, "*x for group in groups for x in group if x"),
        (34, 12, "*group for group in groups"),
    ]
    assert results == (
        [
            FTP153(line=line, column=column, replacement=f"{opening}{body}{closing}")
            for line, column, body in replacements
        ]
        if find_by_version
        else []
    )


@pytest.mark.parametrize("opening,closing", [("[", "]"), ("{", "}"), ("(", ")")])
def test_ftp153_async(runner: Flake8RunnerFixture, opening: str, closing: str) -> None:
    results = runner(
        filename="ftp153_async.txt",
        issue_number="FTP153",
        args=("--ftp-python-version", "3.15.0"),
        open=opening,
        close=closing,
    )
    assert results == [
        FTP153(
            line=7,
            column=5,
            replacement=f"{opening}*group async for group in groups{closing}",
        ),
        FTP153(
            line=8,
            column=5,
            replacement=f"{opening}*group async for group in groups if group{closing}",
        ),
    ]


@pytest.mark.skipif(sys.version_info < (3, 15), reason="Requires Python 3.15 syntax")
def test_ftp153_unpacking(runner: Flake8RunnerFixture) -> None:
    assert not runner(
        filename="ftp153_unpacking.txt",
        issue_number="FTP153",
        args=("--ftp-python-version", "3.15.0"),
    )
