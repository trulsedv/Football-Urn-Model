"""Join the columns of M1A to M1D into the tables of appendices B.1 and B.4.

Computes no model values itself: it only reads what the four chapter4 scripts wrote to results/chapter4. Rerunning it
and seeing no change in the book confirms that the book shows those values:

    uv run python -m scripts.chapter4_table
"""

from pathlib import Path

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters


def main() -> None:
    """Write the tables into the book."""
    columns = read_columns()
    checks = quantity_tables(columns, {"formulas": "formula", "simulation": "simulation"})
    real = columns.dropna()  # the results are only in the Formula and Simulation columns
    fits = quantity_tables(real, {"premier_league": "real", "rough_fit": "fit"})
    rough_fit = [rough_fit_parameters(), group_table(), *fits, gap_table(real), xg_table()]
    write_between_markers([set_up_table()], "docs/book/04-model-mechanics.md", "table 4.2")
    write_between_markers([simulation_sentence(columns)], "docs/book/04-model-mechanics.md", "table 4.8")
    write_between_markers(rough_fit, "docs/book/B-starting-point-and-checks.md", "table B.1")
    write_between_markers(checks, "docs/book/B-starting-point-and-checks.md", "table B.4")


def read_columns() -> pd.DataFrame:
    """Read the four columns and put them side by side.

    Returns
    -------
    pd.DataFrame
        One row per quantity, matchup and statistic, with each column's values and the two standard errors. The results
        have no Premier League or Rough fit values.

    """
    keys = ["quantity", "strength", "home_team", "statistic"]
    columns = pd.read_csv("results/chapter4/formulas.csv").rename(columns={"value": "formulas"})
    for name in ("simulation", "premier_league", "rough_fit"):
        column = pd.read_csv(f"results/chapter4/{name}.csv")
        column = column.rename(columns={"value": name, "standard_error": f"{name}_error"})
        columns = columns.merge(column, on=keys, how="left", validate="one_to_one")
    return columns


def parameter_values(name: str) -> dict[str, int]:
    """Read one set of parameter values, named with the symbols of section 4.2.

    Parameters
    ----------
    name : str
        The file's name in parameters, without .json.

    Returns
    -------
    dict
        Symbol to value.

    """
    s = load_parameters(name)
    return {
        "M_s": s["skill_pool_size"],
        "M_u": s["match_urn_size"],
        "x_H": s["home_balls"],
        "n": s["rounds"],
        "M_t": s["tempo_urn_size"],
        "m_t": s["tempo_urn_red"],
        "K_s": s["who_shoots_draws"],
        "b": s["big_chance_margin"],
        "K_a": s["attacker_draws"],
        "K_d": s["defender_draws"],
        "X_o": s["ordinary_marked_red"] + s["ordinary_marked_white"],
        "x_o": s["ordinary_marked_red"],
        "X_b": s["big_chance_marked_red"] + s["big_chance_marked_white"],
        "x_b": s["big_chance_marked_red"],
    }


def set_up_table() -> str:
    """Lay out what each parameter means, with its example value.

    Returns
    -------
    str
        The table as Markdown.

    """
    meanings = {
        "M_s": "Balls in a skill pool",
        "M_u": "Balls drawn from the skill pool into a match urn",
        "x_H": "Extra red balls for the home team",
        "n": "Rounds in a match",
        "M_t": "Balls in the tempo urn",
        "m_t": "Red balls among them",
        "K_s": "Balls each team draws to decide who shoots",
        "b": "Red balls the shooting team must win by for a big chance",
        "K_a": "Balls the shooting team draws for its shot urn",
        "K_d": "Balls the defending team draws to remove red balls",
        "X_o": "Marked balls for an ordinary chance",
        "x_o": "Red balls among them",
        "X_b": "Marked balls for a big chance",
        "x_b": "Red balls among them",
    }
    values = parameter_values("example")
    rows = [[meaning, f"${symbol}$", str(values[symbol])] for symbol, meaning in meanings.items()]
    return markdown_table("The parameters, with example values", ["Parameter", "Symbol", "Example"], rows)


def rough_fit_parameters() -> str:
    """Lay out the rough fit's parameter values.

    Returns
    -------
    str
        The table as Markdown.

    """
    rows = [[f"${symbol}$", str(value)] for symbol, value in parameter_values("rough_fit").items()]
    s = load_parameters("rough_fit")
    rows.append(["$m_s$ of each season's lowest and highest team", f"{s['red_min']} and {s['red_max']}"])
    return markdown_table("Rough-fit parameter values", ["Parameter", "Value"], rows)


def group_table() -> str:
    """Lay out which Premier League matches each group holds.

    Returns
    -------
    str
        The table as Markdown.

    """
    groups = pd.read_csv("results/chapter4/groups.csv")
    rows = []
    for group in groups.to_dict("records"):
        summed_points = f"{group['sum_low']:.0f} to {group['sum_high']:.0f}"
        difference = f"{group['difference_low']:.0f} to {group['difference_high']:.0f}"
        rows.append([group["strength"], group["home_team"], str(group["matches"]), summed_points, difference])
    header = ["Combined strength", "Home team", "Matches", "Summed points", "Home minus away points"]
    return markdown_table("The nine groups of Premier League matches", header, rows)


def quantity_tables(columns: pd.DataFrame, sources: dict[str, str]) -> list[str]:
    """Lay out two columns side by side for every quantity, with a row for each matchup.

    Parameters
    ----------
    columns : pd.DataFrame
        The result of `read_columns`.
    sources : dict
        The two columns to compare, each with its name in the table.

    Returns
    -------
    list
        One Markdown table for each quantity.

    """
    titles = quantity_titles()
    tables = []
    for quantity in columns["quantity"].unique():
        of_quantity = columns[columns["quantity"] == quantity]
        statistics = of_quantity["statistic"].unique()
        short_names = [statistic.replace("Standard deviation", "SD") for statistic in statistics]
        header = ["Combined strength", "Home team"]
        header += [f"{statistic}, {name}" for statistic in short_names for name in sources.values()]
        rows = []
        for (strength, home_team), matchup in of_quantity.groupby(["strength", "home_team"], sort=False):
            values = matchup.set_index("statistic")[list(sources)]
            cells = []
            for statistic in statistics:
                places = decimals(quantity, statistic)
                cells += [f"{value:.{places}f}" for value in values.loc[statistic]]
            rows.append([strength, home_team, *cells])
        tables.append(markdown_table(titles[quantity], header, rows))
    return tables


def decimals(quantity: str, statistic: str) -> int:
    """Choose how many decimals a statistic is shown with, the same down a whole column.

    Parameters
    ----------
    quantity : str
        The quantity.
    statistic : str
        "Mean", "Standard deviation" or "Skewness", or a result.

    Returns
    -------
    int
        The number of decimals.

    """
    if statistic == "Skewness":
        return 2
    places = {"N": 1, "S": 3, "xG_H": 3, "xG_A": 3, "G_H": 2, "G_A": 2, "Result": 3}
    return places[quantity]


def quantity_titles() -> dict[str, str]:
    """Name every quantity.

    Returns
    -------
    dict
        Quantity to its title.

    """
    return {
        "N": "Shots in a match, N",
        "S": "Home share of shots, S",
        "xG_H": "xG of a home shot",
        "xG_A": "xG of an away shot",
        "G_H": "Home goals",
        "G_A": "Away goals",
        "Result": "Probability of the result",
    }


def simulation_sentence(columns: pd.DataFrame) -> str:
    """Say how far the Simulation column is from the Formula column.

    Parameters
    ----------
    columns : pd.DataFrame
        The result of `read_columns`.

    Returns
    -------
    str
        One sentence.

    """
    gaps = (columns["simulation"] - columns["formulas"]).abs() / columns["simulation_error"]
    return (
        f"The formula lies inside the bars for {gaps.lt(2).sum()} of the {len(gaps)} values, {gaps.lt(2).mean():.0%}, "
        "as expected from chance alone."
    )


def gap_table(columns: pd.DataFrame) -> str:
    """Lay out how far the rough fit is from the Premier League.

    Parameters
    ----------
    columns : pd.DataFrame
        The result of `read_columns`.

    Returns
    -------
    str
        The table as Markdown.

    """
    gaps = (columns["rough_fit"] - columns["premier_league"]) / columns["premier_league_error"]
    squared = columns.assign(squared=gaps**2)
    typical = np.sqrt(squared.groupby(["quantity", "statistic"])["squared"].mean())
    rows = []
    titles = quantity_titles()
    for quantity in columns["quantity"].unique():
        values = [f"{typical[quantity, statistic]:.1f}" for statistic in ("Mean", "Standard deviation", "Skewness")]
        rows.append([titles[quantity], *values])
    title = "Typical gap between the rough fit and the Premier League, in standard errors"
    return markdown_table(title, ["Quantity", "Mean", "SD", "Skewness"], rows)


def xg_table() -> str:
    """Lay out how the shots are spread over ranges of xG.

    Returns
    -------
    str
        The table as Markdown, and a sentence on the values the model cannot or hardly ever give.

    """
    shares = pd.read_csv("results/chapter4/xg_shares.csv")
    hundredths = (100 * shares["xg"]).round()
    edges = [0, 5, 10, 15, 20, 30, 40, 50, 60, 70, 101]
    ranges = pd.cut(hundredths, edges, right=False)
    totals = shares.groupby(ranges, observed=True)[["premier_league", "rough_fit"]].sum()
    rows = []
    for low, high, (real, model) in zip(edges[:-1], edges[1:], totals.to_numpy(), strict=True):
        rows.append([f"{low / 100:.2f} to {(high - 1) / 100:.2f}", f"{real:.1%}", f"{model:.1%}"])
    table = markdown_table("Share of shots by xG", ["xG", "Premier League", "Rough fit"], rows)

    given = shares[shares["can_give"]]
    in_range = shares["xg"].between(given["xg"].min(), given["xg"].max())
    missing = in_range.sum() - len(given)
    one_in_a_million = 1e-6
    rare = shares.loc[shares["rough_fit"] < one_in_a_million, "premier_league"].sum()
    lowest, highest = given["xg"].min(), given["xg"].max()
    sentence = (
        f"The shot urns can give xG from {lowest:.2f} to {highest:.2f}, with {missing} two-decimal values missing in "
        f"between. But {rare:.1%} of the real shots have an xG that the model gives to fewer than one shot in a "
        "million."
    )
    return f"{table}\n\n{sentence}"


def markdown_table(title: str, header: list[str], rows: list[list[str]]) -> str:
    """Format a table as Markdown, with its title above it.

    Parameters
    ----------
    title : str
        The title.
    header : list
        The name of each column.
    rows : list
        The cells of each row.

    Returns
    -------
    str
        The title and the table.

    """
    is_number = [cell.replace(".", "").lstrip("-").isdigit() for cell in rows[0]]
    alignment = ["---:" if number else "---" for number in is_number]
    lines = [header, alignment, *rows]
    table = "\n".join("| " + " | ".join(line) + " |" for line in lines)
    return f"**{title}**\n\n{table}"


def write_between_markers(parts: list[str], chapter: str, marker: str) -> None:
    """Replace the text between a chapter's two markers.

    Parameters
    ----------
    parts : list
        The tables and sentences to write, with a blank line between them.
    chapter : str
        The path of the chapter.
    marker : str
        The name in the chapter's start and end markers.

    """
    path = Path(chapter)
    text = path.read_text(encoding="utf-8")
    start, end = f"<!-- {marker} start -->", f"<!-- {marker} end -->"
    before = text.split(start)[0]
    after = text.split(end)[1]
    tables = "\n\n".join(parts)
    path.write_text(f"{before}{start}\n{tables}\n{end}{after}", encoding="utf-8")
    print(f"Wrote {chapter}")


if __name__ == "__main__":
    main()
