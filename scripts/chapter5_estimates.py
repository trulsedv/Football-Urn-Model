"""What chapter 5's tests share: the first belief about the simulated teams."""

import numpy as np


def even_belief(s: dict[str, int]) -> np.ndarray:
    """Section 5.8: spread a team's starting belief evenly over the skill the simulated teams can have.

    Parameters
    ----------
    s : dict
        The model parameters. The season simulator's teams are centred between red_min and red_max, and move up to 4/15
        of that range away from their centre.

    Returns
    -------
    np.ndarray
        The probability of each m_s.

    """
    reach = 4 * (s["red_max"] - s["red_min"]) / 15
    skill = np.arange(s["skill_pool_size"] + 1)
    possible = (skill >= s["red_min"] - reach) & (skill <= s["red_max"] + reach)
    return possible / possible.sum()
