"""Shared checks for flake8-tergeo."""

from __future__ import annotations

import ast
from collections.abc import Collection

from _flake8_tergeo.ast_util import (
    get_parent,
    in_annotation,
    is_constant_node,
    is_expected_node,
    is_in_type_alias,
    is_in_type_statement,
)
from _flake8_tergeo.interfaces import Issue
from _flake8_tergeo.type_definitions import AnyFunctionDef, IssueGenerator

BOTTOM_TYPES = frozenset(("Never", "NoReturn"))
SOFT_KEYWORDS = frozenset(("match", "case", "type"))


def check_annotation_order(
    node: ast.expr, nodes: Collection[ast.AST]
) -> IssueGenerator:
    """Check the order of annotations."""
    if (
        # check if the have something with typing
        not in_annotation(node)
        and not is_in_type_alias(node)
        and not is_in_type_statement(node)
        # or a union in a isinstance call
        and not (
            (parent := get_parent(node))
            and isinstance(parent, ast.Call)
            and isinstance(parent.func, ast.Name)
            and parent.func.id == "isinstance"
        )
    ):
        return

    for index, annotation_node in enumerate(nodes):
        # not a None
        if not is_constant_node(annotation_node, type(None)):
            continue
        # we are at the end, so the None is fine at this position
        if index + 1 == len(nodes):
            continue
        yield Issue(
            line=annotation_node.lineno,
            column=annotation_node.col_offset,
            issue_number="077",
            message="None should be the last value in an annotation.",
        )


def check_bottom_type_in_union(
    node: ast.expr, nodes: Collection[ast.AST]
) -> IssueGenerator:
    """Check for bottom types in unions."""
    # if we don't check something for typing, we can skip the check
    if (
        not in_annotation(node)
        and not is_in_type_alias(node)
        and not is_in_type_statement(node)
    ):
        return

    if any(
        is_expected_node(subnode, "typing", name)
        for name in BOTTOM_TYPES
        for subnode in nodes
    ):
        yield Issue(
            line=node.lineno,
            column=node.col_offset,
            issue_number="104",
            message="Bottom types (Never/NoReturn) should not be used in unions.",
        )


def check_soft_keyword_name(
    name: str, node: ast.Name | AnyFunctionDef | ast.arg
) -> IssueGenerator:
    """Check if the name is a soft keyword and if so, yield an issue."""
    if name in SOFT_KEYWORDS:
        yield Issue(
            line=node.lineno,
            column=node.col_offset,
            issue_number="144",
            message=f"Avoid using '{name}' as it is a soft keyword.",
        )
