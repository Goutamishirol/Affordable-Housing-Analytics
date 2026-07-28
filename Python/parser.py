"""
Parser module for OECD Affordable Housing ETL.
"""

from typing import Any


def detect_sheet_layout(values: list[list[Any]]) -> str:
    """
    Detect worksheet layout.

    Returns:
        "matrix" -> HC/HM style sheets
        "policy" -> PH style sheets
    """

    # Look at first 15 rows
    preview = " ".join(
        str(cell).lower()
        for row in values[:15]
        for cell in row
        if cell is not None
    )

    policy_keywords = [
        "name of measure",
        "description",
        "eligibility",
        "target group",
        "type of support",
        "level of government",
        "policy",
    ]

    for word in policy_keywords:
        if word in preview:
            return "policy"

    return "matrix"


def extract_matrix_sheet(*args, **kwargs):
    """
    Matrix parser.
    (We'll implement this next.)
    """
    raise NotImplementedError("Matrix parser not implemented yet.")


def extract_policy_sheet(*args, **kwargs):
    """
    Policy parser.
    (We'll implement this after matrix parser.)
    """
    raise NotImplementedError("Policy parser not implemented yet.")