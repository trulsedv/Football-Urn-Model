"""Write the tables of appendix B.6.

Reads what chapter4_game_state wrote to results/chapter4:

    uv run python -m scripts.chapter4_game_state_table
"""

import pandas as pd

from scripts.chapter4_table import markdown_table, write_between_markers


def main() -> None:
    """Write the variance and skewness of the xG into the appendix."""
    cells = pd.read_csv("results/chapter4/game_state_cells.csv")
    tables = [spread_table(cells, quantity) for quantity in ("xG of a home shot", "xG of an away shot")]
    write_between_markers(tables, "docs/book/B-starting-point-and-checks.md", "table B.6")


def spread_table(cells: pd.DataFrame, quantity: str) -> str:
    """Lay out the variance and skewness of the xG, with a row for each group of matches.

    Parameters
    ----------
    cells : pd.DataFrame
        The values of every cell.
    quantity : str
        "xG of a home shot" or "xG of an away shot".

    Returns
    -------
    str
        The table.

    """
    wide = cells[cells["quantity"] == quantity].pivot_table(
        index=["strength", "home_team"],
        columns=["statistic", "game_state"],
        values="value",
        sort=False,
    )
    game_states = ["Home team leads", "Level", "Away team leads"]
    variances = wide["Variance"][game_states].map("{:.4f}".format)
    skewnesses = wide["Skewness"][game_states].map("{:.2f}".format)
    values = pd.concat([variances, skewnesses], axis="columns").to_numpy()
    rows = [[*group, *row] for group, row in zip(wide.index, values, strict=True)]

    names = [f"{statistic}, {state.lower()}" for statistic in ("Variance", "Skewness") for state in game_states]
    return markdown_table(quantity, ["Combined strength", "Home team", *names], rows)


if __name__ == "__main__":
    main()
