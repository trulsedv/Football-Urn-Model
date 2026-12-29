"""Write the tables of appendix B.6.

Reads what chapter4_game_state and chapter4_game_state_model wrote to results/chapter4:

    uv run python -m scripts.chapter4_game_state_table
"""

import pandas as pd

from scripts.chapter4_table import markdown_table, write_between_markers


def main() -> None:
    """Write the summary and the tables of the cells into the appendix."""
    chapter = "docs/book/B-starting-point-and-checks.md"
    write_between_markers([lead_table()], chapter, "table B.6 lead")

    real = pd.read_csv("results/chapter4/game_state_real.csv")
    model = pd.read_csv("results/chapter4/game_state_model.csv")
    tables = [size_table(real), means_table(real, "Shots per minute", "Shots per minute")]
    for quantity in ("Home share of shots", "xG of a home shot", "xG of an away shot"):
        tables += [
            means_table(real, quantity, f"{quantity}, mean, Premier League"),
            means_table(model, quantity, f"{quantity}, mean, model"),
        ]
    tables += [spread_table(real, "xG of a home shot"), spread_table(real, "xG of an away shot")]
    write_between_markers(tables, chapter, "table B.6 cells")


def lead_table() -> str:
    """Lay out what changes from a level score to a lead, in the Premier League and in the model.

    Returns
    -------
    str
        The table.

    """
    real = pd.read_csv("results/chapter4/game_state_lead_real.csv")
    model = pd.read_csv("results/chapter4/game_state_lead_model.csv")
    quantities = {
        "Shots per minute": ("rate", 100, 1, "%"),
        "Leader's share of shots, percentage points": ("share", 100, 1, ""),
        "xG of the leader's shots": ("leader_xg", 1, 3, ""),
        "xG of the opponent's shots": ("opponent_xg", 1, 3, ""),
    }
    header = ["Leading team"]
    rows = [
        [f"{leader.capitalize()}, {strength.lower()}"] for leader, strength in real[["leader", "leader_is"]].to_numpy()
    ]
    for title, (name, scale, decimals, unit) in quantities.items():
        header += [f"{title}, real", f"{title}, model"]
        for row, change, error, model_change in zip(
            rows,
            scale * real[name],
            scale * real[f"{name}_standard_error"],
            scale * model[name],
            strict=True,
        ):
            row.append(f"{change:+.{decimals}f}{unit} ± {error:.{decimals}f}")
            row.append(f"{model_change:+.{decimals}f}{unit}")
    return markdown_table("Change from a level score to a lead", header, rows)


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


def means_table(cells: pd.DataFrame, quantity: str, title: str) -> str:
    """Lay out one quantity's means, with their standard errors.

    Parameters
    ----------
    cells : pd.DataFrame
        The values of every cell, real or from the model.
    quantity : str
        The quantity.
    title : str
        The table's title.

    Returns
    -------
    str
        The table.

    """
    texts = cells["value"].map("{:.3f}".format) + " ± " + cells["standard_error"].map("{:.3f}".format)
    return cell_table(cells, texts, quantity, ["Mean"], title)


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
    title = f"{quantity}, variance and skewness, Premier League"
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
