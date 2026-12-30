"""Write the tables of chapter 4 and of appendices B.1 and B.2 into the book.

Computes no model values itself: it only reads what the other chapter4 scripts wrote to results/chapter4. Rerunning it
and seeing no change in the book confirms that the book shows those values:

    uv run python -m scripts.chapter4_table
"""

import pandas as pd

from football_urn_model.simulate import load_parameters
from scripts.book import markdown_table, write_between_markers


def main() -> None:
    """Write the tables into the book."""
    columns = read_columns()
    chapter, appendix = "docs/book/04-model-mechanics.md", "docs/book/B-data-and-checks.md"
    write_between_markers([set_up_table()], chapter, "table 4.2")
    write_between_markers([simulation_sentence(columns)], chapter, "table 4.9")
    write_between_markers(quantity_tables(columns), appendix, "table B.1")
    write_between_markers([group_table()], appendix, "table B.2 groups")
    write_between_markers([lead_table()], appendix, "table B.2 lead")


def read_columns() -> pd.DataFrame:
    """Read the Formula and the Simulation column and put them side by side.

    Returns
    -------
    pd.DataFrame
        One row per quantity, matchup and statistic, with both values and the simulation's standard error.

    """
    keys = ["quantity", "strength", "home_team", "statistic"]
    columns = pd.read_csv("results/chapter4/formulas.csv").rename(columns={"value": "formulas"})
    simulation = pd.read_csv("results/chapter4/simulation.csv")
    simulation = simulation.rename(columns={"value": "simulation", "standard_error": "simulation_error"})
    return columns.merge(simulation, on=keys, validate="one_to_one")


def example_values() -> dict[str, int]:
    """Read the example values, named with the symbols of section 4.2.

    Returns
    -------
    dict
        Symbol to value.

    """
    s = load_parameters("example")
    return {
        "M_s": s["skill_pool_size"],
        "M_u": s["match_urn_size"],
        "x_H": s["home_balls"],
        "n": s["rounds"],
        "M_t": s["tempo_urn_size"],
        "m_t": s["tempo_urn_red"],
        "K_s": s["who_shoots_draws"],
        "K_L": s["lead_fewer_draws"],
        "X": s["shot_urn_size"],
        "w_o": s["ordinary_urn_white"],
        "w_b": s["big_chance_urn_white"],
        "K_a": s["attacker_draws"],
        "K_d": s["defender_draws"],
        "K_T": s["lead_fewer_defender_draws"],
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
        "K_L": "Balls fewer for the team in the lead",
        "X": "Balls in a shot urn",
        "w_o": "White balls in the ordinary urn",
        "w_b": "White balls in the big-chance urn",
        "K_a": "Balls the shooting team draws to choose between the shot urns",
        "K_d": "Balls the defending team draws against it",
        "K_T": "Balls fewer for the defending team if it is behind",
    }
    values = example_values()
    rows = [[meaning, f"${symbol}$", str(values[symbol])] for symbol, meaning in meanings.items()]
    return markdown_table("The parameters, with example values", ["Parameter", "Symbol", "Example"], rows)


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


def lead_table() -> str:
    """Lay out how the shots change when a team takes the lead.

    Returns
    -------
    str
        The table as Markdown.

    """
    changes = pd.read_csv("results/chapter4/game_state_lead.csv").set_index(["leading_team", "home_team"])
    order = pd.MultiIndex.from_product([["Home", "Away"], ["Weaker", "Equal", "Stronger"]], names=changes.index.names)
    changes = changes.loc[order].reset_index()
    rows = [
        [
            f"{change['leading_team']} team",
            change["home_team"],
            f"{100 * change['share']:+.0f} points",
            f"{change['xg']:+.3f}",
            f"{change['rate']:+.0%}",
        ]
        for change in changes.to_dict("records")
    ]
    header = [
        "In the lead",
        "Home team is",
        "The leader's share of the shots",
        "xG of the leader's shots",
        "Shots per minute",
    ]
    return markdown_table("What changes from a level score to a lead", header, rows)


def quantity_tables(columns: pd.DataFrame) -> list[str]:
    """Lay out the two columns side by side for every quantity, with a row for each matchup.

    Parameters
    ----------
    columns : pd.DataFrame
        The result of `read_columns`.

    Returns
    -------
    list
        One Markdown table for each quantity.

    """
    titles = quantity_titles()
    sources = {"formulas": "formula", "simulation": "simulation"}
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


if __name__ == "__main__":
    main()
