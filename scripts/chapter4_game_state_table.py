"""Write the tables of appendix B.6.

Reads what chapter4_game_state wrote to results/chapter4:

    uv run python -m scripts.chapter4_game_state_table
"""

import pandas as pd

from scripts.chapter4_table import markdown_table, write_between_markers


def main() -> None:
    """Write the summary and the tables of the cells into the appendix."""
    chapter = "docs/book/B-starting-point-and-checks.md"
    write_between_markers([lead_table()], chapter, "table B.6 lead")

    cells = pd.read_csv("results/chapter4/game_state_cells.csv")
    tables = [size_table(cells), means_table(cells, "Shots per minute"), means_table(cells, "Home share of shots")]
    for quantity in ("xG of a home shot", "xG of an away shot"):
        tables += [means_table(cells, quantity), spread_table(cells, quantity)]
    write_between_markers(tables, chapter, "table B.6 cells")


def lead_table() -> str:
    """Lay out what changes from a level score to a lead.

    Returns
    -------
    str
        The table.

    """
    changes = pd.read_csv("results/chapter4/game_state_lead.csv")
    quantities = {
        "Shots per minute": ("rate", 100, 1, "%"),
        "Leader's share of shots, percentage points": ("share", 100, 1, ""),
        "xG of the leader's shots": ("leader_xg", 1, 3, ""),
        "xG of the opponent's shots": ("opponent_xg", 1, 3, ""),
    }
    rows = []
    for change in changes.to_dict("records"):
        row = [f"{change['leader'].capitalize()}, {change['leader_is'].lower()}"]
        for name, scale, decimals, unit in quantities.values():
            value = scale * change[name]
            standard_error = scale * change[f"{name}_standard_error"]
            row.append(f"{value:+.{decimals}f}{unit} ± {standard_error:.{decimals}f}")
        rows.append(row)
    return markdown_table("Change from a level score to a lead", ["Leading team", *quantities], rows)


def size_table(cells: pd.DataFrame) -> str:
    """Lay out how much data each cell holds.

    Parameters
    ----------
    cells : pd.DataFrame
        The values of every cell.

    Returns
    -------
    str
        The table.

    """
    texts = cells["value"].map("{:.0f}".format)
    return cell_table(cells, texts, "Size", ["Matches", "Segments", "Minutes", "Shots"], "Size of the cells")


def means_table(cells: pd.DataFrame, quantity: str) -> str:
    """Lay out one quantity's means, with their standard errors.

    Parameters
    ----------
    cells : pd.DataFrame
        The values of every cell.
    quantity : str
        The quantity.

    Returns
    -------
    str
        The table.

    """
    texts = cells["value"].map("{:.3f}".format) + " ± " + cells["standard_error"].map("{:.3f}".format)
    return cell_table(cells, texts, quantity, ["Mean"], f"{quantity}, mean")


def spread_table(cells: pd.DataFrame, quantity: str) -> str:
    """Lay out the variance and skewness of the xG.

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
    texts = (
        cells["value"].map("{:.4f}".format).where(cells["statistic"] == "Variance", cells["value"].map("{:.2f}".format))
    )
    title = f"{quantity}, variance and skewness"
    return cell_table(cells, texts, quantity, ["Variance", "Skewness"], title)


def cell_table(cells: pd.DataFrame, texts: pd.Series, quantity: str, statistics: list[str], title: str) -> str:
    """Lay out a row for each group of matches and a column for each game state.

    Parameters
    ----------
    cells : pd.DataFrame
        The values of every cell.
    texts : pd.Series
        Every value as it is to be written.
    quantity : str
        The quantity to lay out.
    statistics : list
        The statistics to lay out, each with its own three columns.
    title : str
        The table's title.

    Returns
    -------
    str
        The table.

    """
    in_table = cells.assign(text=texts)[cells["quantity"] == quantity]
    wide = in_table.pivot_table(
        index=["strength", "home_team"],
        columns=["statistic", "game_state"],
        values="text",
        aggfunc="first",
        sort=False,
    )
    game_states = ["Home team leads", "Level", "Away team leads"]
    columns = [(statistic, game_state) for statistic in statistics for game_state in game_states]
    names = [state if len(statistics) == 1 else f"{statistic}, {state.lower()}" for statistic, state in columns]
    rows = [[*group, *values] for group, values in zip(wide.index, wide[columns].to_numpy(), strict=True)]
    return markdown_table(title, ["Combined strength", "Home team", *names], rows)


if __name__ == "__main__":
    main()
