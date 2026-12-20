"""Write chapter 5's table and the numbers of its checks into the book.

Computes no model values itself: it only reads what the other chapter5 scripts wrote to results/chapter5:

    uv run python -m scripts.chapter5_table
"""

import pandas as pd

from scripts.chapter4_table import markdown_table, write_between_markers


def main() -> None:
    """Write the table and the sentence into the chapter."""
    chapter = "docs/book/05-inference.md"
    write_between_markers([check_sentence()], chapter, "check 5.9")
    write_between_markers([coverage_table()], chapter, "table 5.11")


def check_sentence() -> str:
    """Say how well the lookup table agrees with simulated shots.

    Returns
    -------
    str
        One sentence.

    """
    check = pd.read_csv("results/chapter5/check.csv")
    within, kinds = check["within_two"].sum(), check["kinds_of_shot"].sum()
    return (
        f"The simulated share lies within two standard errors of the calculated probability for {within} of {kinds} "
        f"kinds of shot, {within / kinds:.0%}, as expected from chance alone."
    )


def coverage_table() -> str:
    """Lay out how often the true skill lies inside the 80% interval.

    Returns
    -------
    str
        The table as Markdown.

    """
    coverage = pd.read_csv("results/chapter5/coverage.csv")
    names = {"As assumed": "As the inference assumes", "Curves": "Constant, then curves"}
    rows = []
    for skill, sigma in coverage[["skill", "sigma"]].drop_duplicates().to_numpy():
        of_case = coverage["skill"].eq(skill) & coverage["sigma"].eq(sigma)
        inside = coverage[of_case].set_index("matches")["inside"]
        after = [f"{inside[matches]:.0%}" for matches in (1, 10, 38, 48, 76)]
        rows.append([names[skill], str(sigma), *after])
    header = [
        "How skill changes",
        "Assumed $\\sigma$",
        "1 match",
        "10 matches",
        "38 matches",
        "48 matches",
        "76 matches",
    ]
    return markdown_table("Share of true skills inside the 80% interval", header, rows)


if __name__ == "__main__":
    main()
