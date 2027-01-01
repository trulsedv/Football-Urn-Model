"""Chapter 4: play matches by the rules of section 4.1, with the small example urns of section 4.2."""

import numpy as np
import pandas as pd

from football_urn_model.simulate import load_parameters, play_match, simulate_match

s = load_parameters("example")
home_skill, away_skill = 25, 15  # red balls among the 100 in each team's skill pool
seed = 1  # another seed gives another match

print("1. One match, draw by draw. Rounds without a shot are left out.")
team = {True: "Home", False: "Away"}
goals = {True: 0, False: 0}
for step in play_match(home_skill, away_skill, s, np.random.default_rng(seed)):
    name = step["name"]
    if name == "tempo" and step["is_shot"]:
        print(f"\nRound {step['round']}: a shot, at {goals[True]}-{goals[False]}")
    elif name == "match urn":
        who = team[step["is_home"]]
        print(f"{who} fills its match urn: {step['red']} red of {step['balls']}, and {step['extra_red']} extra red")
    elif name == "who shoots":
        print(f"   Who shoots?   {team[step['is_home']]} draws {step['red']} red of {step['balls']}")
    elif name == "attack":
        who = team[step["is_home"]]
        print(f"   {who} shoots.  {who} draws {step['red']} red of {step['balls']}")
    elif name == "defence":
        who = team[step["is_home"]]
        kind = "a big chance" if step["is_big_chance"] else "an ordinary chance"
        print(f"   {who} defends. {who} draws {step['red']} red of {step['balls']}: {kind}")
    elif name == "shot urn":
        xg = step["shot_urn_red"] / s["shot_urn_size"]
        print(f"   Shot urn:     1 + {step['red_drawn']} red of {s['shot_urn_size']}: xG {xg:.2f}")
    elif name == "last ball":
        goals[step["is_home"]] += step["is_goal"]
        result = f"red, GOAL for {team[step['is_home']]}" if step["is_goal"] else "white, no goal"
        print(f"   Last ball:    {result}")
print(f"\nFull time: Home {goals[True]}-{goals[False]} Away")

print("\n2. The shots of the same match. The lead is the home team's, before the shot.")
shots = pd.DataFrame(simulate_match(home_skill, away_skill, s, np.random.default_rng(seed)))
print(shots)

print("\n3. The average of 1,000 matches between the same teams.")
rng = np.random.default_rng(seed)
matches = [pd.DataFrame(simulate_match(home_skill, away_skill, s, rng)) for _ in range(1000)]
all_shots = pd.concat(matches)
totals = all_shots.groupby("is_home").agg(
    shots=("xg", "size"),
    big_chances=("is_big_chance", "sum"),
    xg=("xg", "sum"),
    goals=("is_goal", "sum"),
)
per_match = totals / len(matches)
print(per_match)
