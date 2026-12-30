"""Chapter 4's formulas: what the rules of the game lead to when the match urns are given, and appendix B's averages.

Most results are arrays with a row for each number of red balls the home team may have drawn into its match urn (m_u)
and a column for each number the away team may have drawn. An array with one part for each game state has it first: 0 is
a level score, 1 the home team in the lead, and -1, the last part, the away team in the lead.
"""

import numpy as np


def hypergeometric(red: np.ndarray, size: int, draws: int) -> np.ndarray:
    """Section 4.3: compute the probability of each number of red balls when drawing without replacement.

    The binomial coefficients are computed through their logarithms, which is fast and works for large urns.

    Parameters
    ----------
    red : np.ndarray
        Red balls in the urn, one value for each urn to compute.
    size : int
        Balls in the urn.
    draws : int
        Balls drawn.

    Returns
    -------
    np.ndarray
        A row for each urn, and a column for each number of red balls from 0 to `draws`.

    """
    log_factorials = np.append(0, np.cumsum(np.log(np.arange(1, size + 1))))
    red = np.asarray(red)[:, np.newaxis]
    red_drawn = np.arange(draws + 1)
    white_drawn = draws - red_drawn
    red_left = red - red_drawn
    white_left = size - red - white_drawn

    # A draw is impossible if it would leave fewer than 0 balls of a colour; its logarithm is then not used.
    possible = (red_left >= 0) & (white_left >= 0)
    log_red_ways = log_factorials[red] - log_factorials[red_drawn] - log_factorials[red_left.clip(0)]
    log_white_ways = log_factorials[size - red] - log_factorials[white_drawn] - log_factorials[white_left.clip(0)]
    log_all_ways = log_factorials[size] - log_factorials[draws] - log_factorials[size - draws]
    return np.where(possible, np.exp(log_red_ways + log_white_ways - log_all_ways), 0)


def shot_counts(s: dict[str, int]) -> np.ndarray:
    """Section 4.4: compute the probability of each number of shots in a match.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    np.ndarray
        The probability of 0, 1, 2, ... shots, up to the number that only one match in 10^12 exceeds.

    """
    n, p_t = s["rounds"], s["tempo_urn_red"] / s["tempo_urn_size"]
    counts = np.arange(n + 1)
    log_factorials = np.append(0, np.cumsum(np.log(np.arange(1, n + 1))))
    log_ways = log_factorials[n] - log_factorials[counts] - log_factorials[n - counts]
    probabilities = np.exp(log_ways + counts * np.log(p_t) + (n - counts) * np.log(1 - p_t))
    left_out = 1e-12
    is_enough = probabilities.cumsum() > 1 - left_out
    return probabilities[: is_enough.argmax() + 1]


def home_shot_probability(s: dict[str, int], urns: np.ndarray) -> np.ndarray:
    """Section 4.5: compute the probability q that the home team takes a shot, in each game state.

    Parameters
    ----------
    s : dict
        The model parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for, the same for both teams.

    Returns
    -------
    np.ndarray
        The probability for each game state, home m_u and away m_u. It is not a number where every draw is a tie.

    """
    fewer = s["lead_fewer_draws"]
    probabilities = []
    for home_fewer, away_fewer in ((0, 0), (fewer, 0), (0, fewer)):
        home = home_draw(s, urns, s["who_shoots_draws"] - home_fewer)
        away = away_draw(s, urns, s["who_shoots_draws"] - away_fewer)
        difference = np.subtract.outer(np.arange(home.shape[1]), np.arange(away.shape[1]))
        home_more = home @ (difference > 0) @ away.T
        away_more = home @ (difference < 0) @ away.T
        decided = home_more + away_more
        probabilities.append(np.divide(home_more, decided, out=np.full_like(decided, np.nan), where=decided > 0))
    return np.array(probabilities)


def home_draw(s: dict[str, int], urns: np.ndarray, draws: int) -> np.ndarray:
    """Compute the probability of each number of red balls the home team draws from its match urn.

    Parameters
    ----------
    s : dict
        The model parameters.
    urns : np.ndarray
        The red balls the team drew into its match urn, without its extra balls.
    draws : int
        Balls drawn from the match urn.

    Returns
    -------
    np.ndarray
        A row for each match urn, and a column for each number of red balls drawn.

    """
    return hypergeometric(urns + s["home_balls"], s["match_urn_size"] + s["home_balls"], draws)


def away_draw(s: dict[str, int], urns: np.ndarray, draws: int) -> np.ndarray:
    """Compute the probability of each number of red balls the away team draws from its match urn.

    Parameters
    ----------
    s : dict
        The model parameters.
    urns : np.ndarray
        The red balls the team drew into its match urn.
    draws : int
        Balls drawn from the match urn.

    Returns
    -------
    np.ndarray
        A row for each match urn, and a column for each number of red balls drawn.

    """
    return hypergeometric(urns, s["match_urn_size"], draws)


def big_chance_probability(s: dict[str, int], urns: np.ndarray) -> np.ndarray:
    """Section 4.6: compute the probability that a shot is a big chance.

    Parameters
    ----------
    s : dict
        The model parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for, the same for both teams.

    Returns
    -------
    np.ndarray
        The probability by shooting team (home, away), whether it leads (no, yes), home m_u and away m_u.

    """
    k_a, k_d = s["attacker_draws"], s["defender_draws"]
    home_attack, away_attack = home_draw(s, urns, k_a), away_draw(s, urns, k_a)
    of_home, of_away = [], []
    for defended in (k_d, k_d - s["lead_fewer_defender_draws"]):
        has_more = np.arange(k_a + 1)[:, np.newaxis] > np.arange(defended + 1)
        of_home.append(home_attack @ has_more @ away_draw(s, urns, defended).T)
        of_away.append((away_attack @ has_more @ home_draw(s, urns, defended).T).T)
    return np.array([of_home, of_away])


def xg_probabilities(s: dict[str, int]) -> np.ndarray:
    """Section 4.7: compute the probability of each xG for an ordinary and for a big chance.

    Parameters
    ----------
    s : dict
        The model parameters.

    Returns
    -------
    np.ndarray
        A row for each kind of chance (ordinary, big), and a column for each number of red balls in the shot urn, from
        1 to X - 1.

    """
    red = s["shot_urn_size"] - 2
    whites = (s["ordinary_urn_white"], s["big_chance_urn_white"])
    return np.stack([reds_before_second_white(red, white) for white in whites])


def reds_before_second_white(red: int, white: int) -> np.ndarray:
    """Section 4.7: compute how many red balls are drawn before the second white ball, when none are put back.

    Parameters
    ----------
    red : int
        Red balls in the urn.
    white : int
        White balls in the urn, at least two.

    Returns
    -------
    np.ndarray
        The probability of each number of red balls from 0 to `red`.

    """
    log_factorials = np.append(0, np.cumsum(np.log(np.arange(1, red + white + 1))))
    drawn = np.arange(red + 1)
    left = red - drawn
    log_ways_left = log_factorials[left + white - 2] - log_factorials[left] - log_factorials[white - 2]
    log_all_ways = log_factorials[red + white] - log_factorials[red] - log_factorials[white]
    return (drawn + 1) * np.exp(log_ways_left - log_all_ways)


def xg_moments(s: dict[str, int], urns: np.ndarray) -> np.ndarray:
    """Section 4.7: compute the mean, mean square and mean cube of a shot's xG, both kinds of chance together.

    Parameters
    ----------
    s : dict
        The model parameters.
    urns : np.ndarray
        The numbers of red balls drawn into a match urn to compute for, the same for both teams.

    Returns
    -------
    np.ndarray
        By shooting team (home, away), whether it leads (no, yes), power (1, 2, 3), home m_u and away m_u.

    """
    xg = np.arange(1, s["shot_urn_size"]) / s["shot_urn_size"]
    of_ordinary, of_big = xg_probabilities(s) @ (xg ** np.array([[1], [2], [3]])).T
    big = big_chance_probability(s, urns)[:, :, np.newaxis]
    ordinary_moments, big_moments = of_ordinary[:, np.newaxis, np.newaxis], of_big[:, np.newaxis, np.newaxis]
    return (1 - big) * ordinary_moments + big * big_moments


def goal_probabilities(home_shot: np.ndarray, mean_xg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Section 4.8: compute the probability that the next shot is a home goal, and that it is an away goal.

    Parameters
    ----------
    home_shot : np.ndarray
        The result of `home_shot_probability`.
    mean_xg : np.ndarray
        The mean xG by shooting team, whether it leads, home m_u and away m_u.

    Returns
    -------
    tuple
        The two probabilities, each for every game state, home m_u and away m_u.

    """
    home_goal = home_shot * mean_xg[0][[0, 1, 0]]
    away_goal = (1 - home_shot) * mean_xg[1][[0, 0, 1]]
    return home_goal, away_goal


def follow_shots(
    s: dict[str, int],
    home_shot: np.ndarray,
    home_goal: np.ndarray,
    away_goal: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Appendix B.1: follow the home team's shots through the match, for every pair of match urns.

    For every goal difference it keeps the probability of being there, and the sums of the home team's shots so far, of
    their squares and of their cubes, each counted with that probability.

    Parameters
    ----------
    s : dict
        The model parameters.
    home_shot : np.ndarray
        The result of `home_shot_probability`.
    home_goal : np.ndarray
        The probability that a shot is a home goal, from `goal_probabilities`.
    away_goal : np.ndarray
        The same for an away goal.

    Returns
    -------
    tuple
        The expected number of shots in each game state. The mean, mean square and mean cube of the home share of shots,
        for matches with shots. Both for every pair of match urns.

    """
    largest = 10  # the goal difference stays between -10 and 10
    state = np.sign(np.arange(-largest, largest + 1))
    q, home_goal, away_goal = home_shot[state], home_goal[state], away_goal[state]
    sums = np.zeros((4, *q.shape))  # the probability, then the powers 1, 2 and 3
    sums[0, largest] = 1

    counts = shot_counts(s)
    at_least = counts[::-1].cumsum()[::-1]
    shots = np.zeros_like(home_shot)
    share = np.zeros((3, *home_shot.shape[1:]))
    powers = np.arange(1, 4)[:, np.newaxis, np.newaxis]
    for shot in range(1, len(counts)):
        shots[0] += at_least[shot] * sums[0, largest]
        shots[1] += at_least[shot] * sums[0, largest + 1 :].sum(axis=0)
        shots[-1] += at_least[shot] * sums[0, :largest].sum(axis=0)

        after_home_shot = add_one(sums)
        after_goal = moved(home_goal * after_home_shot, away_goal * sums)
        sums = (q - home_goal) * after_home_shot + (1 - q - away_goal) * sums + after_goal
        share += counts[shot] / at_least[1] * sums[1:].sum(axis=1) / shot**powers
    return shots, share


def follow_goals(s: dict[str, int], home_goal: np.ndarray, away_goal: np.ndarray) -> np.ndarray:
    """Section 4.8: follow the goal difference through the match, for every pair of match urns.

    With each goal difference go the sums of the home team's goals so far, of their squares and of their cubes, as in
    appendix B.1.

    Parameters
    ----------
    s : dict
        The model parameters.
    home_goal : np.ndarray
        The probability that a shot is a home goal, from `goal_probabilities`.
    away_goal : np.ndarray
        The same for an away goal.

    Returns
    -------
    np.ndarray
        At the end of the match, the probability of each goal difference from -15 to 15, and with it the three sums of
        the home team's goals. The powers from 0 to 3 are the first axis, and the goal differences the second.

    """
    largest = 15
    state = np.sign(np.arange(-largest, largest + 1))
    home_goal, away_goal = home_goal[state], away_goal[state]
    sums = np.zeros((4, *home_goal.shape))
    sums[0, largest] = 1

    counts = shot_counts(s)
    at_end = counts[0] * sums
    for shot in range(1, len(counts)):
        after_goal = moved(home_goal * add_one(sums), away_goal * sums)
        sums = (1 - home_goal - away_goal) * sums + after_goal
        at_end += counts[shot] * sums
    return at_end


def add_one(sums: np.ndarray) -> np.ndarray:
    """Find the sums of (x + 1), (x + 1)^2 and (x + 1)^3 from those of x, x^2 and x^3.

    Parameters
    ----------
    sums : np.ndarray
        The probability, and the sums of x, x^2 and x^3.

    Returns
    -------
    np.ndarray
        The probability, and the new sums.

    """
    zero, one, two, three = sums
    return np.stack([zero, one + zero, two + 2 * one + zero, three + 3 * two + 3 * one + zero])


def moved(home_goals: np.ndarray, away_goals: np.ndarray) -> np.ndarray:
    """Move what follows a home goal one goal difference up, and what follows an away goal one down.

    At the largest differences that are followed, a further goal changes nothing. The same team still leads.

    Parameters
    ----------
    home_goals : np.ndarray
        The part of the sums where the home team scores, with the goal difference as the second axis.
    away_goals : np.ndarray
        The part where the away team scores.

    Returns
    -------
    np.ndarray
        The two parts added together after the move.

    """
    after = np.zeros_like(home_goals)
    after[:, 1:] += home_goals[:, :-1]
    after[:, :-1] += away_goals[:, 1:]
    after[:, -1] += home_goals[:, -1]
    after[:, 0] += away_goals[:, 0]
    return after


def goal_moments(at_end: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Appendix B.1: compute the moments of the two teams' goals. The away team's are the home team's minus the lead.

    Parameters
    ----------
    at_end : np.ndarray
        The result of `follow_goals`.

    Returns
    -------
    tuple
        Mean, mean square and mean cube of the home and the away team's goals.

    """
    largest = at_end.shape[1] // 2
    d = np.arange(-largest, largest + 1)[:, np.newaxis, np.newaxis]
    zero, one, two, three = at_end
    of_away = [one - d * zero, two - 2 * d * one + d**2 * zero, three - 3 * d * two + 3 * d**2 * one - d**3 * zero]
    return at_end[1:].sum(axis=1), np.stack(of_away).sum(axis=1)


def result_probabilities(difference: np.ndarray) -> np.ndarray:
    """Section 4.8: add up the goal differences that give a home win, a draw and an away win.

    Parameters
    ----------
    difference : np.ndarray
        The probability of each goal difference, from the largest away win to the largest home win.

    Returns
    -------
    np.ndarray
        The probability of a home win, a draw and an away win.

    """
    level = len(difference) // 2
    return np.stack([difference[level + 1 :].sum(axis=0), difference[level], difference[:level].sum(axis=0)])


def central_moments(raw: np.ndarray) -> np.ndarray:
    """Turn mean, mean square and mean cube into mean, standard deviation and skewness.

    Parameters
    ----------
    raw : np.ndarray
        Mean, mean square and mean cube.

    Returns
    -------
    np.ndarray
        Mean, standard deviation and skewness.

    """
    mean, square, cube = raw
    variance = square - mean**2
    third = cube - 3 * mean * variance - mean**3
    standard_deviation = np.sqrt(variance)
    return np.array([mean, standard_deviation, third / standard_deviation**3])
