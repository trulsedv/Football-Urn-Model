"""Chapter 5: play 30 matches between two teams, and estimate their red balls from the shots."""

import numpy as np
import pandas as pd

from football_urn_model.inference import lookup_tables, match_likelihoods, summarise, update
from football_urn_model.simulate import load_parameters, simulate_match

settings = load_parameters("example")
rng = np.random.default_rng(seed=1)
matches = [pd.DataFrame(simulate_match(25, 15, settings, rng)).assign(match=number) for number in range(30)]
shots = pd.concat(matches)

belief = np.zeros(settings["skill_pool_size"] + 1)
belief[:41] = 1 / 41  # before the first match, every skill from 0 to 40 red balls is equally probable
home_belief, away_belief = belief, belief
tables = lookup_tables(settings, np.stack([home_belief, away_belief]))
likelihoods = match_likelihoods(settings, tables, shots)
for likelihood in likelihoods:
    home_belief, away_belief = update(home_belief, away_belief, likelihood, tables.match_urns)
    print(summarise(np.stack([home_belief, away_belief])))
