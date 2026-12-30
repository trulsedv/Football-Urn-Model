"""What a tempo pool would change: a tempo urn that is drawn from a larger pool before each match (section 8.3).

Some matches then get a redder tempo urn than others, so the number of shots varies more. A match with such a pool is a
match with an ordinary tempo urn, averaged over the urns that can be drawn. Writes results/chapter8/tempo_pool.csv:

    uv run python -m scripts.chapter8_tempo_pool
"""

import numpy as np
import pandas as pd

from football_urn_model.comparison import compare, log_scores
from football_urn_model.data import load_seasons
from football_urn_model.fitting import follow_teams, observe
from football_urn_model.inference import Tables
from football_urn_model.mechanics import hypergeometric, shot_counts
from football_urn_model.prediction import average, match_urn_pairs, result_table
from football_urn_model.simulate import load_parameters
from scripts.book import save_results


def main() -> None:
    """Predict the results with and without a tempo pool, and save how the shots vary and how good the scores are."""
    s = load_parameters("fitted")
    matches, shots = load_seasons(range(2014, 2025))
    observed = observe(matches, shots[~shots["is_own_goal"]])
    before, tables = follow_teams(s, observed)
    pairs = match_urn_pairs(before, tables)
    without = log_scores(average(pairs, result_table(s, tables)), matches)

    is_training = matches["season"].lt(2024).to_numpy()
    real_spread = observed.counts[is_training].sum(axis=1).std()
    rows = []
    for size in (5000, 3500, 2500, 2000):
        counts, results = average_over_tempo_urns(s, size, tables)
        scores = log_scores(average(pairs, results), matches)
        gains = [compare(scores[season], without[season]) for season in (is_training, ~is_training)]
        gains = pd.DataFrame(gains, index=["Training", "Validation"]).rename_axis("seasons").reset_index()
        rows.append(gains.assign(tempo_urn_size=size, shots_spread=spread(counts), real_shots_spread=real_spread))
    save_results(pd.concat(rows), "tempo_pool", chapter=8)


def average_over_tempo_urns(s: dict[str, int], size: int, tables: Tables) -> tuple[np.ndarray, np.ndarray]:
    """Average the number of shots and the results over the tempo urns that can be drawn.

    Parameters
    ----------
    s : dict
        The model parameters.
    size : int
        The number of balls in the tempo urn.
    tables : Tables
        The lookup tables.

    Returns
    -------
    tuple
        The probability of each number of shots, and the probability of each result by home m_u and away m_u.

    """
    counts = np.zeros(200)
    results = np.zeros((3, len(tables.urns), len(tables.urns)))
    for red, probability in zip(*tempo_urns(s, size), strict=True):
        with_urn = s | {"tempo_urn_size": size, "tempo_urn_red": int(red)}
        of_urn = shot_counts(with_urn)
        counts[: len(of_urn)] += probability * of_urn
        results += probability * result_table(with_urn, tables)
    return counts, results


def tempo_urns(s: dict[str, int], size: int) -> tuple[np.ndarray, np.ndarray]:
    """List the tempo urns that can be drawn from a tempo pool of 90,000 balls with the red share of the fitted urn.

    Neighbouring numbers of red balls give nearly the same matches, so every third number is enough.

    Parameters
    ----------
    s : dict
        The model parameters.
    size : int
        The number of balls that are drawn from the pool.

    Returns
    -------
    tuple
        The numbers of red balls in the tempo urn, and the probability of each.

    """
    pool = 90_000
    red_in_pool = round(pool * s["tempo_urn_red"] / s["tempo_urn_size"])
    probabilities = hypergeometric(np.array([red_in_pool]), pool, size)[0]
    unlikely = 1e-7
    red = np.flatnonzero(probabilities > unlikely)[::3]
    return red, probabilities[red] / probabilities[red].sum()


def spread(probabilities: np.ndarray) -> float:
    """Compute the standard deviation of a number of shots.

    Parameters
    ----------
    probabilities : np.ndarray
        The probability of 0, 1, 2, ... shots.

    Returns
    -------
    float
        The standard deviation.

    """
    number = np.arange(len(probabilities))
    mean = probabilities @ number
    return np.sqrt(probabilities @ number**2 - mean**2)


if __name__ == "__main__":
    main()
