"""Write the table of section 4.8: chapter 4's formulas evaluated for one example match.

Every value comes from the formulas of sections 4.2 to 4.7, with the parameters in model_settings(). The table is
written into docs/book/04-model-mechanics.md between its table markers, so rerunning the script and finding no change
in the chapter confirms that the chapter shows what the formulas give:

    uv run python scripts/table_chapter4.py
"""

from math import comb, sqrt
from pathlib import Path

from football_urn_model.simulate import model_settings


def main() -> None:
    s = model_settings()
    example = example_match()

    rows = match_urn_rows(s, example)
    rows += shot_count_rows(s)
    rows += who_shoots_rows(s, example)
    rows += xg_rows(s, example)
    rows += goal_and_result_rows(example)

    table = markdown_table(rows)
    write_into_chapter(table, Path("docs/book/04-model-mechanics.md"))
    print(table)


def example_match() -> dict:
    """Return the example of section 4.8: skill pools, match urns, shot count and xG lists.

    Returns:
        The example's values, named by the book's symbols.

    """
    return {
        "m_s_H": 20,  # red balls in the home team's skill pool
        "m_s_A": 15,  # ... and the away team's
        "m_u_H": 4,  # red balls drawn into the home match urn, the mean for m_s_H (h-marked balls not counted)
        "m_u_A": 3,  # ... and the away match urn, the mean for m_s_A
        "N": 25,  # shots in the match, the mean shot count
        "xg_H": [0.1, 0.1, 0.2, 0.4],  # the home team's shots
        "xg_A": [0.1, 0.3],  # the away team's shots
    }


def hypergeometric(red: int, total: int, draws: int) -> list[float]:
    """Return the probability of drawing 0 to `draws` red balls without replacement.

    Returns:
        One probability for each number of red balls drawn.

    """
    return [comb(red, i) * comb(total - red, draws - i) / comb(total, draws) for i in range(draws + 1)]


def moments(distribution: dict[float, float]) -> tuple[float, float, float]:
    """Return the mean, variance and skewness of a distribution given as value to probability.

    Returns:
        Mean, variance and skewness.

    """
    mean = sum(p * v for v, p in distribution.items())
    variance = sum(p * (v - mean) ** 2 for v, p in distribution.items())
    skewness = sum(p * (v - mean) ** 3 for v, p in distribution.items()) / variance**1.5
    return mean, variance, skewness


def match_urn_rows(s: dict, example: dict) -> list[tuple]:
    """Section 4.2: the red balls in each match urn, from the closed forms for the hypergeometric draw.

    Returns:
        Table rows (section, quantity, statistic, value).

    """
    big, size, home_balls = s["skill_pool_size"], s["match_urn_size"], s["home_balls"]
    rows = []
    for team, red, added, label in (
        ("home", example["m_s_H"], home_balls, ", h-marked included"),
        ("away", example["m_s_A"], 0, ""),
    ):
        p = red / big
        mean = size * p + added
        variance = size * p * (1 - p) * (big - size) / (big - 1)
        skew_top = (big - 2 * red) * (big - 2 * size) * sqrt(big - 1)
        skewness = skew_top / ((big - 2) * sqrt(size * red * (big - red) * (big - size)))
        quantity = f"Red balls in the {team} match urn{label}, skill pool with {red} red"
        rows += [("4.2", quantity, "Mean", mean), ("4.2", quantity, "Variance", variance)]
        rows += [("4.2", quantity, "Skewness", skewness)]
    return rows


def shot_count_rows(s: dict) -> list[tuple]:
    """Section 4.3: the binomial number of shots in a match.

    Returns:
        Table rows (section, quantity, statistic, value).

    """
    n, p = s["rounds"], s["tempo_urn_red"] / s["tempo_urn_size"]
    quantity = "Shots in a match, N"
    return [
        ("4.3", quantity, "Mean", n * p),
        ("4.3", quantity, "Variance", n * p * (1 - p)),
        ("4.3", quantity, "Skewness", (1 - 2 * p) / sqrt(n * p * (1 - p))),
    ]


def shot_probabilities(s: dict, example: dict) -> dict[str, float]:
    """Section 4.4: the probabilities of a tie, of the home team attacking, and of a home or away big chance.

    Returns:
        P_tie, q, beta_H and beta_A.

    """
    draws, margin, home_balls = s["who_shoots_draws"], s["big_chance_margin"], s["home_balls"]
    p_home = hypergeometric(example["m_u_H"] + home_balls, s["match_urn_size"] + home_balls, draws)
    p_away = hypergeometric(example["m_u_A"], s["match_urn_size"], draws)
    pairs = [(i, j, p_home[i] * p_away[j]) for i in range(draws + 1) for j in range(draws + 1)]
    tie = sum(p for i, j, p in pairs if i == j)
    return {
        "P_tie": tie,
        "q": sum(p for i, j, p in pairs if i > j) / (1 - tie),
        "beta_H": sum(p for i, j, p in pairs if i - j >= margin) / (1 - tie),
        "beta_A": sum(p for i, j, p in pairs if j - i >= margin) / (1 - tie),
    }


def who_shoots_rows(s: dict, example: dict) -> list[tuple]:
    """Section 4.4: who shoots, the kind of chance, and the home share of N shots.

    Returns:
        Table rows (section, quantity, statistic, value).

    """
    probabilities = shot_probabilities(s, example)
    q, shots = probabilities["q"], example["N"]
    share = f"Home share of shots, S, given {shots} shots"
    return [
        ("4.4", "A tie in the draw for who shoots, P_tie", "Probability", probabilities["P_tie"]),
        ("4.4", "The home team attacks, q", "Probability", q),
        ("4.4", "A home big chance, beta_H", "Probability", probabilities["beta_H"]),
        ("4.4", "An away big chance, beta_A", "Probability", probabilities["beta_A"]),
        ("4.4", share, "Mean", q),
        ("4.4", share, "Variance", q * (1 - q) / shots),
        ("4.4", share, "Skewness", (1 - 2 * q) / sqrt(shots * q * (1 - q))),
    ]


def xg_distribution(attack: tuple[int, int], defence: tuple[int, int], marked: tuple[int, int], s: dict) -> dict:
    """Section 4.5: the xG distribution of one kind of shot, for match urns given as (red, size).

    Returns:
        xG value to probability.

    """
    marked_red, marked_size = marked
    distribution: dict[float, float] = {}
    for k_a, p_a in enumerate(hypergeometric(*attack, s["attacker_draws"])):
        for k_d, p_d in enumerate(hypergeometric(*defence, s["defender_draws"])):
            c = min(k_a, k_d)
            xg = (marked_red + k_a - c) / (marked_size + s["attacker_draws"] - c)
            distribution[xg] = distribution.get(xg, 0) + p_a * p_d
    return distribution


def xg_rows(s: dict, example: dict) -> list[tuple]:
    """Section 4.5: the mean, variance and skewness of the xG for each team and kind of chance.

    Returns:
        Table rows (section, quantity, statistic, value).

    """
    home = (example["m_u_H"] + s["home_balls"], s["match_urn_size"] + s["home_balls"])
    away = (example["m_u_A"], s["match_urn_size"])
    ordinary_red, big_red = s["ordinary_marked_red"], s["big_chance_marked_red"]
    ordinary = (ordinary_red, ordinary_red + s["ordinary_marked_white"])
    big = (big_red, big_red + s["big_chance_marked_white"])
    rows = []
    for team, attack, defence in (("home", home, away), ("away", away, home)):
        for kind, marked in (("an ordinary", ordinary), ("a big", big)):
            mean, variance, skewness = moments(xg_distribution(attack, defence, marked, s))
            quantity = f"xG of {kind} chance for the {team} team"
            rows += [("4.5", quantity, "Mean", mean), ("4.5", quantity, "Variance", variance)]
            rows += [("4.5", quantity, "Skewness", skewness)]
    return rows


def goal_distribution(xgs: list[float]) -> list[float]:
    """Section 4.6: the distribution of a team's goals, the coefficients of the product over its shots.

    Returns:
        The probability of 0, 1, ... goals.

    """
    distribution = [1.0]
    for xg in xgs:
        no_goal = [p * (1 - xg) for p in distribution] + [0.0]
        goal = [0.0] + [p * xg for p in distribution]
        distribution = [a + b for a, b in zip(no_goal, goal, strict=True)]
    return distribution


def goal_and_result_rows(example: dict) -> list[tuple]:
    """Sections 4.6 and 4.7: each team's goals given its shots' xG, and the result.

    Returns:
        Table rows (section, quantity, statistic, value).

    """
    rows = []
    for team, xgs in (("Home", example["xg_H"]), ("Away", example["xg_A"])):
        variance = sum(xg * (1 - xg) for xg in xgs)
        skewness = sum(xg * (1 - xg) * (1 - 2 * xg) for xg in xgs) / variance**1.5
        quantity = f"{team} goals, given shots with xG {', '.join(str(xg) for xg in xgs)}"
        rows += [("4.6", quantity, "Mean", sum(xgs)), ("4.6", quantity, "Variance", variance)]
        rows += [("4.6", quantity, "Skewness", skewness)]

    home, away = goal_distribution(example["xg_H"]), goal_distribution(example["xg_A"])
    pairs = [(i, j, p * r) for i, p in enumerate(home) for j, r in enumerate(away)]
    rows += [
        ("4.7", "Home win", "Probability", sum(p for i, j, p in pairs if i > j)),
        ("4.7", "Draw", "Probability", sum(p for i, j, p in pairs if i == j)),
        ("4.7", "Away win", "Probability", sum(p for i, j, p in pairs if i < j)),
    ]
    return rows


def markdown_table(rows: list[tuple]) -> str:
    """Format the rows as a Markdown table with a Formula column.

    Returns:
        The table as Markdown.

    """
    lines = ["| Section | Quantity | Statistic | Formula |", "| --- | --- | --- | ---: |"]
    lines += [f"| {section} | {quantity} | {statistic} | {value:.4g} |" for section, quantity, statistic, value in rows]
    return "\n".join(lines)


def write_into_chapter(table: str, chapter: Path) -> None:
    """Replace the text between the chapter's table markers with the table."""
    start, end = "<!-- table 4.8 start -->", "<!-- table 4.8 end -->"
    text = chapter.read_text(encoding="utf-8")
    before = text.split(start)[0]
    after = text.split(end)[1]
    chapter.write_text(f"{before}{start}\n{table}\n{end}{after}", encoding="utf-8")


if __name__ == "__main__":
    main()
