"""Write the tables of section 4.8: chapter 4's formulas for nine kinds of matchup, given only the skill pools.

Each value combines the formulas of sections 4.2 to 4.6 over the match urns that the skill pools can give, with the
example parameters in parameters/example.json. The tables are written into docs/book/04-model-mechanics.md between
its table markers, so rerunning the script and finding no change in the chapter confirms that the chapter shows what
the formulas give:

    uv run python scripts/table_chapter4.py
"""

from math import comb, sqrt
from pathlib import Path

from football_urn_model.simulate import load_parameters


def main() -> None:
    s = load_parameters("example")
    matchups = example_matchups()

    shots = shot_count_moments(s)
    rows = {"N": [], "S": [], "xG_H": [], "xG_A": [], "G_H": [], "G_A": []}
    for home_red, away_red in matchups:
        cells = match_urn_cells(s, home_red, away_red)
        values = matchup_values(s, cells)
        values["N"] = shots
        for name, moments in values.items():
            rows[name].append((home_red, away_red, *moments))
    tables = [parameter_table(s)] + [quantity_table(name, rows[name]) for name in rows]

    text = "\n\n".join(tables)
    write_into_chapter(text, Path("docs/book/04-model-mechanics.md"))
    print(text)


def example_matchups() -> list[tuple[int, int]]:
    """Return the nine matchups of section 4.8 as (home red balls, away red balls) in the skill pools.

    Returns:
        Three sums of red balls (26, 34, 42), each with the home team 6 red balls weaker, equal and 6 stronger.

    """
    return [
        ((total + difference) // 2, (total - difference) // 2) for total in (26, 34, 42) for difference in (-6, 0, 6)
    ]


def hypergeometric(red: int, total: int, draws: int) -> list[float]:
    """Return the probability of drawing 0 to `draws` red balls without replacement.

    Returns:
        One probability for each number of red balls drawn.

    """
    return [comb(red, i) * comb(total - red, draws - i) / comb(total, draws) for i in range(draws + 1)]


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


def match_urn_cells(s: dict, home_red: int, away_red: int) -> list[dict]:
    """Sections 4.2, 4.4 and 4.5 for every pair of match urns the two skill pools can give.

    The pair where both match urns are all red is left out: who shoots is never decided there (section 4.4), and its
    probability is below 1e-15 for every matchup of section 4.8.

    Returns:
        One dict per pair of match urns: its probability w, q, beta_H, beta_A, and the four xG distributions.

    """
    size, home_balls, draws, margin = (
        s["match_urn_size"],
        s["home_balls"],
        s["who_shoots_draws"],
        s["big_chance_margin"],
    )
    w_home = hypergeometric(home_red, s["skill_pool_size"], size)
    w_away = hypergeometric(away_red, s["skill_pool_size"], size)
    ordinary = (s["ordinary_marked_red"], s["ordinary_marked_red"] + s["ordinary_marked_white"])
    big = (s["big_chance_marked_red"], s["big_chance_marked_red"] + s["big_chance_marked_white"])

    cells = []
    for j in range(size + 1):
        for k in range(size + 1):
            home, away = (j + home_balls, size + home_balls), (k, size)
            p_home, p_away = hypergeometric(*home, draws), hypergeometric(*away, draws)
            pairs = [(a, b, p_home[a] * p_away[b]) for a in range(draws + 1) for b in range(draws + 1)]
            tie = sum(p for a, b, p in pairs if a == b)
            if tie > 1 - 1e-12:
                continue
            cells.append({
                "w": w_home[j] * w_away[k],
                "q": sum(p for a, b, p in pairs if a > b) / (1 - tie),
                "beta_H": sum(p for a, b, p in pairs if a - b >= margin) / (1 - tie),
                "beta_A": sum(p for a, b, p in pairs if b - a >= margin) / (1 - tie),
                "ordinary_H": xg_distribution(home, away, ordinary, s),
                "big_H": xg_distribution(home, away, big, s),
                "ordinary_A": xg_distribution(away, home, ordinary, s),
                "big_A": xg_distribution(away, home, big, s),
            })
    return cells


def mixture_moments(parts: list[tuple[float, float, float, float]]) -> tuple[float, float, float]:
    """Combine distributions given as (weight, mean, variance, third central moment) into one mixture.

    Returns:
        The mixture's mean, variance and skewness.

    """
    total = sum(w for w, _, _, _ in parts)
    raw1 = sum(w * m for w, m, _, _ in parts) / total
    raw2 = sum(w * (v + m**2) for w, m, v, _ in parts) / total
    raw3 = sum(w * (t + 3 * m * v + m**3) for w, m, v, t in parts) / total
    variance = raw2 - raw1**2
    third = raw3 - 3 * raw1 * raw2 + 2 * raw1**3
    return raw1, variance, third / variance**1.5


def distribution_parts(distribution: dict[float, float], weight: float) -> tuple[float, float, float, float]:
    """Turn a distribution given as value to probability into (weight, mean, variance, third central moment).

    Returns:
        The weight and the distribution's first three moments.

    """
    mean = sum(p * v for v, p in distribution.items())
    variance = sum(p * (v - mean) ** 2 for v, p in distribution.items())
    third = sum(p * (v - mean) ** 3 for v, p in distribution.items())
    return weight, mean, variance, third


def inverse_shot_moments(n: int, p_t: float) -> tuple[float, float]:
    """Section 4.3: E[1/N] and E[1/N^2] over the binomial shot count, for matches with at least one shot.

    Returns:
        E[1/N] and E[1/N^2].

    """
    shots = [(j, comb(n, j) * p_t**j * (1 - p_t) ** (n - j)) for j in range(1, n + 1)]
    at_least_one = sum(p for _, p in shots)
    inverse = sum(p / j for j, p in shots) / at_least_one
    inverse_square = sum(p / j**2 for j, p in shots) / at_least_one
    return inverse, inverse_square


def matchup_values(s: dict, cells: list[dict]) -> dict[str, tuple[float, float, float]]:
    """Mean, variance and skewness of the home share of shots, each team's xG per shot and each team's goals.

    Given the match urns, the home share of N shots is binomial over N (section 4.4), a team's shot is an ordinary or
    a big chance with the xG distributions of section 4.5, and each round gives a home goal with probability
    p_t times the home team's chance of a shot that scores, so a team's goals are binomial over the rounds
    (sections 4.3 to 4.6). Each is then averaged over the match urns with their probabilities w (section 4.2).

    Returns:
        Name to (mean, variance, skewness).

    """
    n, p_t = s["rounds"], s["tempo_urn_red"] / s["tempo_urn_size"]
    inverse, inverse_square = inverse_shot_moments(n, p_t)

    parts = {"S": [], "xG_H": [], "xG_A": [], "G_H": [], "G_A": []}
    for cell in cells:
        q, w = cell["q"], cell["w"]
        parts["S"].append((w, q, q * (1 - q) * inverse, q * (1 - q) * (1 - 2 * q) * inverse_square))
        for team, attacks in (("H", q), ("A", 1 - q)):
            beta = cell[f"beta_{team}"]
            ordinary, big = cell[f"ordinary_{team}"], cell[f"big_{team}"]
            parts[f"xG_{team}"].append(distribution_parts(ordinary, w * (attacks - beta)))
            parts[f"xG_{team}"].append(distribution_parts(big, w * beta))
            mean_ordinary = distribution_parts(ordinary, 1)[1]
            mean_big = distribution_parts(big, 1)[1]
            gamma = p_t * ((attacks - beta) * mean_ordinary + beta * mean_big)
            goals = (w, n * gamma, n * gamma * (1 - gamma), n * gamma * (1 - gamma) * (1 - 2 * gamma))
            parts[f"G_{team}"].append(goals)
    return {name: mixture_moments(part) for name, part in parts.items()}


def shot_count_moments(s: dict) -> tuple[float, float, float]:
    """Section 4.3: the mean, variance and skewness of the binomial number of shots, the same for every matchup.

    Returns:
        Mean, variance and skewness.

    """
    n, p = s["rounds"], s["tempo_urn_red"] / s["tempo_urn_size"]
    return n * p, n * p * (1 - p), (1 - 2 * p) / sqrt(n * p * (1 - p))


def parameter_table(s: dict) -> str:
    """Format the parameter values as a Markdown table, with the symbols of section 4.1.

    Returns:
        The table as Markdown.

    """
    values = {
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
    lines = ["**Example parameter values**", "", "| Parameter | Value |", "| --- | ---: |"]
    lines += [f"| ${symbol}$ | {value} |" for symbol, value in values.items()]
    return "\n".join(lines)


def quantity_table(name: str, rows: list[tuple]) -> str:
    """Format one quantity as a Markdown table: a row per matchup and statistic, a column per source of values.

    Returns:
        The table as Markdown.

    """
    titles = {
        "N": "Shots in a match, N",
        "S": "Home share of shots, S",
        "xG_H": "xG of a home shot",
        "xG_A": "xG of an away shot",
        "G_H": "Home goals",
        "G_A": "Away goals",
    }
    lines = [f"**{titles[name]}**", "", "| Home red | Away red | Statistic | Formula |", "| ---: | ---: | --- | ---: |"]
    for home_red, away_red, *moments in rows:
        for statistic, value in zip(("Mean", "Variance", "Skewness"), moments, strict=True):
            lines.append(f"| {home_red} | {away_red} | {statistic} | {value:.4g} |")
    return "\n".join(lines)


def write_into_chapter(text: str, chapter: Path) -> None:
    """Replace the text between the chapter's table markers with the tables."""
    start, end = "<!-- table 4.8 start -->", "<!-- table 4.8 end -->"
    chapter_text = chapter.read_text(encoding="utf-8")
    before = chapter_text.split(start)[0]
    after = chapter_text.split(end)[1]
    chapter.write_text(f"{before}{start}\n{text}\n{end}{after}", encoding="utf-8")


if __name__ == "__main__":
    main()
