"""Chapter 4 and appendix B.1: the xG of a shot, and the formulas against the simulator for nine matchups.

Uses the example parameters. Writes results/chapter4/formulas.csv and simulation.csv, and puts them in the book:

    uv run python -m scripts.check_formulas
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import batched

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from football_urn_model.mechanics import big_chance_probability, hypergeometric, xg_probabilities
from football_urn_model.simulate import load_parameters, simulate_match
from scripts.shared.book import markdown_table, save_figure, save_results, write_between_markers
from scripts.shared.nine_groups import (
    average_over_match_urns,
    describe_matches,
    example_matchups,
    match_sums,
    matchup_rows,
    moments_given_match_urns,
    weighted_average,
)
from scripts.shared.nine_groups_figure import draw_figure, quantity_titles


def main() -> None:
    """Compute and play the nine matchups, and put them next to each other in the book."""
    save_results(compute_matchups(), "formulas", chapter=4)
    save_results(play_matchups(), "simulation", chapter=4)

    columns = read_columns()
    chapter = "docs/book/04-model-mechanics.md"
    write_between_markers([set_up_table()], chapter, "table 4.2")
    write_between_markers([xg_table()], chapter, "table 4.7")
    write_between_markers([simulation_sentence(columns)], chapter, "table 4.9")
    write_between_markers(quantity_tables(columns), "docs/book/B-data-and-checks.md", "table B.1")
    draw_xg()
    names = {"simulation": "Simulated matches, with two standard errors to each side", "formulas": "Formula"}
    draw_figure(columns, names, "4-formulas-and-simulation")


def compute_matchups() -> pd.DataFrame:
    """Compute the Formula column.

    Returns
    -------
    pd.DataFrame
        One row per quantity, matchup and statistic.

    """
    s = load_parameters("example")
    urns = np.arange(s["match_urn_size"] + 1)
    given_urns = moments_given_match_urns(s, urns)

    columns = []
    for (strength, home_team), red_balls in example_matchups().items():
        home_urns, away_urns = hypergeometric(np.array(red_balls), s["skill_pool_size"], s["match_urn_size"])
        weights = np.outer(home_urns, away_urns)
        moments = average_over_match_urns(given_urns, weights)
        columns.append(matchup_rows(moments, strength, home_team))
        counts, results = given_urns["Result"]
        probabilities = weighted_average(results, weights * counts)
        columns.append(result_rows(probabilities, strength, home_team))
    return pd.concat(columns, ignore_index=True)


def result_rows(probabilities: np.ndarray, strength: str, home_team: str) -> pd.DataFrame:
    """Lay out one matchup's results as rows of a column of the tables of appendix B.1.

    Parameters
    ----------
    probabilities : np.ndarray
        The probability of a home win, a draw and an away win.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    pd.DataFrame
        One row per result.

    """
    rows = pd.DataFrame({"statistic": ["Home win", "Draw", "Away win"], "value": probabilities})
    rows["quantity"] = "Result"
    rows["strength"] = strength
    rows["home_team"] = home_team
    return rows[["quantity", "strength", "home_team", "statistic", "value"]]


def play_matchups() -> pd.DataFrame:
    """Play the matchups, and make the Simulation column.

    Returns
    -------
    pd.DataFrame
        One row per quantity, matchup and statistic, with standard errors.

    """
    batches = 16  # batches of 2,500 matches for each matchup, 40,000 matches in all
    matchups = example_matchups()
    tasks = [(*red_balls, batch) for red_balls in matchups.values() for batch in range(batches)]
    with ProcessPoolExecutor() as pool:
        played = list(pool.map(play_batch, tasks))

    columns = []
    for (strength, home_team), matchup_batches in zip(matchups, batched(played, batches), strict=True):
        matches = np.concatenate(matchup_batches)
        moments = describe_matches(matches, strength, home_team)
        results = describe_results(matches, strength, home_team)
        columns.extend([moments, results])
    return pd.concat(columns, ignore_index=True)


def play_batch(task: tuple[int, int, int]) -> np.ndarray:
    """Play one matchup 2,500 times.

    Parameters
    ----------
    task : tuple
        The home and the away team's red balls, and the number of the batch. Together they seed the draws.

    Returns
    -------
    np.ndarray
        The sums of every match, from `match_sums`.

    """
    home_red, away_red, _ = task
    s = load_parameters("example")
    rng = np.random.default_rng(task)
    sums = []
    for _ in range(2_500):
        shots = simulate_match(home_red, away_red, s, rng)
        is_home = np.array([shot["is_home"] for shot in shots], dtype=bool)
        is_goal = np.array([shot["is_goal"] for shot in shots], dtype=bool)
        xg = np.array([shot["xg"] for shot in shots], dtype=float)
        home_goals = (is_goal & is_home).sum()
        away_goals = (is_goal & ~is_home).sum()
        sums.append(match_sums(is_home, xg, home_goals, away_goals))
    return np.array(sums)


def describe_results(matches: np.ndarray, strength: str, home_team: str) -> pd.DataFrame:
    """Compute how often one matchup's matches end in a home win, a draw and an away win, with standard errors.

    Parameters
    ----------
    matches : np.ndarray
        The result of `match_sums` for every match.
    strength : str
        The teams' combined strength: "Low", "Middle" or "High".
    home_team : str
        The home team against the away team: "Weaker", "Equal" or "Stronger".

    Returns
    -------
    pd.DataFrame
        One row per result, with its share of the matches and the standard error.

    """
    home_goals, away_goals = matches[:, 4, 1], matches[:, 5, 1]
    results = np.array([home_goals > away_goals, home_goals == away_goals, home_goals < away_goals])
    shares = results.mean(axis=1)
    rows = result_rows(shares, strength, home_team)
    rows["standard_error"] = np.sqrt(shares * (1 - shares) / len(matches))
    return rows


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


def xg_of_kinds() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Section 4.7: compute the xG of a home shot at a level score, when both teams have drawn four red balls.

    Returns
    -------
    tuple
        The values of xG; how often each occurs, for an ordinary chance, a big chance and any shot; and the share of all
        shots that are of each kind.

    """
    s = load_parameters("example")
    xg = np.arange(1, s["shot_urn_size"]) / s["shot_urn_size"]
    ordinary, big = xg_probabilities(s)
    home_shot, not_leading = 0, 0
    c = big_chance_probability(s, urns=np.array([4]))[home_shot, not_leading].item()
    return xg, np.array([ordinary, big, (1 - c) * ordinary + c * big]), np.array([1 - c, c, 1])


def xg_table() -> str:
    """Lay out the mean, standard deviation and skewness of the xG for each kind of chance and for any shot.

    Returns
    -------
    str
        The table as Markdown.

    """
    xg, kinds, shares = xg_of_kinds()
    rows = []
    for name, probabilities, share in zip(["Ordinary chance", "Big chance", "Any shot"], kinds, shares, strict=True):
        mean = probabilities @ xg
        deviation = np.sqrt(probabilities @ (xg - mean) ** 2)
        skewness = probabilities @ (xg - mean) ** 3 / deviation**3
        rows.append([name, f"{share:.0%}", f"{mean:.3f}", f"{deviation:.3f}", f"{skewness:.2f}"])
    header = ["Kind", "Share of the shots", "Mean", "Standard deviation", "Skewness"]
    return markdown_table("The xG of a shot, with example values", header, rows)


def draw_xg() -> None:
    """Draw how often each xG occurs, for each kind of chance alone and for any shot."""
    xg, kinds, shares = xg_of_kinds()
    titles = ["Each kind of chance alone", "Any shot, on a logarithmic scale"]
    figure = make_subplots(cols=2, subplot_titles=titles, horizontal_spacing=0.1)
    colors = {"Ordinary chance": "#257de0", "Big chance": "#f47230"}
    figure.add_trace(go.Bar(x=xg, y=kinds[2], marker_color="#d0d0d0", name="Any shot"), row=1, col=2)
    for (name, color), alone, share in zip(colors.items(), kinds, shares, strict=False):
        style = {"mode": "lines+markers", "line_color": color, "name": name}
        figure.add_trace(go.Scatter(x=xg, y=alone, showlegend=False, **style), row=1, col=1)
        figure.add_trace(go.Scatter(x=xg, y=share * alone, **style), row=1, col=2)
    figure.update_xaxes(title_text="xG", range=[0, 1])
    figure.update_yaxes(title_text="Probability", tickformat=".1~%")
    figure.update_yaxes(rangemode="tozero", col=1)
    figure.update_yaxes(type="log", range=[-4, 0], tickvals=[0.0001, 0.001, 0.01, 0.1, 1], tickformat=".2~%", col=2)
    save_figure(figure, "4-xg", height=480)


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
