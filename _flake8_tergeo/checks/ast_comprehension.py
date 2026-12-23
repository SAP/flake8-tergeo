"""Comprehension checks."""

from __future__ import annotations

import ast

from _flake8_tergeo.global_options import get_python_version
from _flake8_tergeo.interfaces import Issue
from _flake8_tergeo.registry import register
from _flake8_tergeo.type_definitions import IssueGenerator


@register(ast.ListComp, ast.SetComp, ast.GeneratorExp)
def check_comprehension(
    node: ast.ListComp | ast.SetComp | ast.GeneratorExp,
) -> IssueGenerator:
    """Check for final flattening loops."""
    if get_python_version() < (3, 15) or len(node.generators) < 2:
        return

    final_loop = node.generators[-1]
    if final_loop.ifs or final_loop.is_async:
        return
    if not (
        isinstance(node.elt, ast.Name)
        and isinstance(final_loop.target, ast.Name)
        and node.elt.id == final_loop.target.id
    ):
        return

    replacement = type(node)(
        elt=ast.Starred(value=final_loop.iter, ctx=ast.Load()),
        generators=node.generators[:-1],
    )
    yield Issue(
        line=node.lineno,
        column=node.col_offset,
        issue_number="153",
        message=f"Use unpacking in comprehensions instead: {ast.unparse(replacement)}.",
    )
