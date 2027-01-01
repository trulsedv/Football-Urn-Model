"""Chapter 5: find out how good two teams are from their shots, when we know the right answer."""

import numpy as np
import pandas as pd

from football_urn_model.inference import lookup_tables, match_likelihoods, summarise, update
from football_urn_model.simulate import load_parameters, simulate_match

s = load_parameters("example")
rng = np.random.default_rng(seed=1)  # another seed gives other matches
home_skill, away_skill = 25, 15  # the right answer, which the inference does not get to see

print("1. The shots of 30 matches between the two teams. The inference uses only these columns.")
matches = [pd.DataFrame(simulate_match(home_skill, away_skill, s, rng)).assign(match=n) for n in range(30)]
shots = pd.concat(matches)[["match", "is_home", "lead", "xg"]]
print(shots)

print("\n2. Before the first match, every skill from 0 to 40 red balls is equally probable (section 5.8).")
skills = np.arange(s["skill_pool_size"] + 1)
highest = 40
start = (skills <= highest) / (highest + 1)
home_belief, away_belief = start, start

print("\n3. How well the shots of each match fit every pair of match urns (sections 5.2 and 5.3).")
tables = lookup_tables(s, np.stack([home_belief, away_belief]))
likelihoods = match_likelihoods(s, tables, shots)
print("   Matches, home match urns, away match urns:", likelihoods.shape)
best_home, best_away = np.unravel_index(likelihoods[0].argmax(), likelihoods[0].shape)
print("   Best fit to the first match:", tables.urns[best_home], "and", tables.urns[best_away], "red balls")

print("\n4. Update the beliefs after each match (section 5.6). Each line has the 10%, 50% and 90% points.")
print(f"   The right answer is {home_skill} and {away_skill}.")
for number, likelihood in enumerate(likelihoods, start=1):
    home_belief, away_belief = update(home_belief, away_belief, likelihood, tables.match_urns)
    home_points, away_points = summarise(np.stack([home_belief, away_belief]))
    print(f"   After match {number}: home {home_points}, away {away_points}")
