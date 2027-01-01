"""Chapter 4: play one match with the small example urns of section 4.2, and print every step."""

import numpy as np

from football_urn_model.simulate import load_parameters, play_match

settings = load_parameters("example")
rng = np.random.default_rng(seed=1)

for step in play_match(home_red_balls=25, away_red_balls=15, settings=settings, rng=rng):
    print(step)
