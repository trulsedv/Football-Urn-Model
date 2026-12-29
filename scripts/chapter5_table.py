"""Write chapter 5's table and the numbers of its checks into the book.

Computes no model values itself: it only reads what the other chapter5 scripts wrote to results/chapter5:

    uv run python -m scripts.chapter5_table
"""

from itertools import product

import numpy as np
import pandas as pd

from scripts.chapter4_table import markdown_table, write_between_markers


def main() -> None:
    """Write the table and the sentences into the book."""
    chapter = "docs/book/05-inference.md"
    write_between_markers([check_sentence()], chapter, "check 5.9")
    write_between_markers([shortcut_sentence()], "docs/book/A-computation.md", "check A.2")
    write_between_markers([coverage_table()], chapter, "table 5.11")
    write_between_markers([places_table()], "docs/book/B-data-and-checks.md", "table B.5")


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
        f"kinds of shot, {within / kinds:.0%}."
    )


def shortcut_sentence() -> str:
    """Say how much the shortcuts of appendix A change the result.

    Returns
    -------
    str
        One sentence.

    """
    gap = pd.read_csv("results/chapter5/check.csv")["shortcut_gap"].max()
    exponent = int(np.ceil(np.log10(gap)))
    return (
        "As a check, a simulated match was also computed without the shortcuts of this appendix, with every match urn "
        f"and every pair of skill pools. The probabilities differ by less than $10^{{{exponent}}}$ of the largest one."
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
    measures = {"inside_league": "Against the league average", "inside": "Number of red balls"}
    rows = []
    cases = coverage[["skill", "sigma"]].drop_duplicates().to_numpy()
    for (column, measure), (skill, sigma) in product(measures.items(), cases):
        of_case = coverage["skill"].eq(skill) & coverage["sigma"].eq(sigma)
        inside = coverage[of_case].set_index("matches")[column]
        after = [f"{inside[matches]:.0%}" for matches in (1, 10, 38, 48, 76)]
        rows.append([measure, names[skill], str(sigma), *after])
    header = [
        "Skill measured as",
        "How skill changes",
        "Assumed $\\sigma$",
        "1 match",
        "10 matches",
        "38 matches",
        "48 matches",
        "76 matches",
    ]
    return markdown_table("Share of true skills inside the 80% interval", header, rows)


def places_table() -> str:
    """Lay out the team's place in the league in each season of appendix B.5.

    Returns
    -------
    str
        The table as Markdown.

    """
    places = pd.read_csv("results/chapter5/places.csv").round(0).astype(int)
    header = ["Season", "Points", "Points its skill would give", "Place by points", "Place by true skill"]
    rows = places.astype(str).to_numpy().tolist()
    return markdown_table("The team's ten seasons", header, rows)


if __name__ == "__main__":
    main()
