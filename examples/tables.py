"""Appendix A.1: print the lookup tables of the inference for the small example urns of section 4.2."""

import numpy as np

from football_urn_model.inference import label_tables, lookup_tables
from football_urn_model.simulate import load_parameters

settings = load_parameters("example")
belief = np.zeros(settings["skill_pool_size"] + 1)
belief[:41] = 1 / 41  # every skill from 0 to 40 red balls is equally probable

tables = lookup_tables(settings, belief[np.newaxis])
for name, table in label_tables(tables).items():
    print(f"\n{name}\n{table.round(2).to_string()}")
