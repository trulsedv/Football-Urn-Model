# Appendix D. Inference from goals

This appendix shows how the inference can use goals instead of shots. Shots with xG are not always available, while final scores are easy to get. The price is that goals hold more luck than shots (section 2.5), so more matches are needed to judge a team.

## D.1 What changes

Only the likelihood $L(D \mid j, k)$ of section 5.3 changes. The match is played by the same rules, and there are still shots with an xG, but we do not see them. The likelihood must therefore be the probability of the goals, added up over all the shots that could have led to them. Section D.2 does this when the goal times are known, and section D.3 when only the final score is.

Chapter 4 has already done most of this work. In game state $g$, a shot is a home goal with probability $a_g$ and an away goal with probability $b_g$ (section 4.8). Both depend on the match urns, and they take in who shoots and every xG the shot could have had.

## D.2 When the goal times are known

The goal times show how long the match was in each game state and which team scored there. A round gives a shot with probability $p_t$ (section 4.4), so in game state $g$ it gives a home goal with probability $p_t \thinspace a_g$, an away goal with probability $p_t \thinspace b_g$ and no goal with probability $1 - p_t (a_g + b_g)$. Let goal $i$ be scored in game state $g_i$ by team $t_i$, and let $n_g$ be the number of rounds without a goal in game state $g$. When the match urns are known, the rounds in a game state are independent, so the likelihood is

$$
L(D \mid j, k) = \prod_{i: t_i = H} p_t \thinspace a_{g_i} \prod_{i: t_i = A} p_t \thinspace b_{g_i} \prod_{g} \big(1 - p_t (a_g + b_g)\big)^{n_g}
$$

The $n$ rounds are spread evenly over the 90 minutes, which gives ten a minute with the fitted parameters. Added time has no rounds of its own, and its goals count as scored in minute 45 or 90. Own goals are left out of the first two products, as in section 5.1, but they count in the score and so change the game state.

The third product says little about skill. The number of shots is the same whoever plays, and when one team gets more and better shots, the other gets fewer and poorer ones. The sum $a_g + b_g$ is therefore nearly the same for most pairs of match urns. What tells the teams apart is who scored, and whether that team was ahead, level or behind.

## D.3 When only the final score is known

Without goal times, every order of the goals has to be counted. Let $U_i(y, z)$ be the probability that the score is $y$–$z$ after $i$ shots. It starts at $U_0(0, 0) = 1$ and is followed from shot to shot like the goal difference in section 4.8:

$$
U_{i+1}(y, z) = \big(1 - a_{g(y - z)} - b_{g(y - z)}\big) U_i(y, z) + a_{g(y - 1 - z)} \thinspace U_i(y - 1, z) + b_{g(y - z + 1)} \thinspace U_i(y, z - 1)
$$

Here $g(d)$ is the game state when the home team is $d$ goals ahead. The likelihood of a match that ended $y$–$z$ is then

$$
L(D \mid j, k) = \sum_i P(N = i) \thinspace U_i(y, z)
$$

Own goals cannot be told from the others here, so they count as ordinary goals. The likelihood depends only on the score and the match urns, so it can be computed once for every score and kept in a lookup table, like those of appendix A.1.

## D.4 What stays the same

Everything after the likelihood is used as it is: the average over the match urns (section 5.4), the update of the beliefs (section 5.6), the drift (section 5.7) and the prediction of the next match (chapter 6). The beliefs become wider by themselves, since goals tell the teams apart more slowly.

The parameters of chapter 8 can also be kept. They describe the game, the drift and the starting beliefs, and none of these depend on what we observe. They could not all be found from goals alone: in section D.2, the tempo urn and the xG enter only through the products $p_t \thinspace a_g$ and $p_t \thinspace b_g$, so many shots with a low xG look the same as few with a high one. For a league without shot data, some of them would have to be taken from a league that has it.
