# Appendix A. Computation

> **Done.** See the status table in [README.md](README.md).

This appendix shows how the inference of chapter 5 and the predictions of chapter 6 are computed. It adds nothing to the model. It only shows how to get the same numbers without doing the same work many times.

## A.1 The lookup tables

Everything the inference needs from chapter 4 fits in three lookup tables. They depend on the parameters and not on the matches, so they are computed once and used for every match, until the parameters change.

The first two are for shots, and have one number for every pair of match urns. One holds the probability $q_g$ that the home team shoots, for each of the three game states. The other holds the probability $c$ of a big chance, for a home and for an away shot, and for a team that leads and one that does not. The xG of a shot then only decides how probable it is for each kind of chance. That follows from section 5.5, and is the same for every pair of match urns.

The third table, $W$, holds the probability of every match urn for every skill pool, $W_{s j} = h(j \mid s, M_s, M_u)$ from section 4.3. It has a row for each number of red balls in the skill pool, $s$, and a column for each number in the match urn, $j$.

Not every match urn is needed. Numbers of red balls that no team could draw with a probability above $10^{-9}$ are left out. Among the rest, two neighbouring numbers give nearly the same result, since everything changes smoothly from one to the next. It is therefore enough to use some of them, two thirds of a standard deviation of the draw apart, and let each count for its neighbours too. With the rough-fit parameters of appendix B.3, this means every sixth number.

## A.2 One match

The first step is the likelihood of the match for every pair of match urns, $\Lambda_{j k} = L(D \mid j, k)$. The probability of each shot comes from the first two tables, and the shots are multiplied together. The product of many small numbers can become too small for a computer to store, so the logarithms are added instead, and $\Lambda$ is scaled so that its largest number is 1. This scaling does no harm, since the beliefs are scaled to add up to 1 in the end.

The next step is the update. Section 5.6 writes it as a sum over every pair of skill pools, and with 1501 possible skills for each team, that is more than two million pairs. There is a shorter way. First, each belief about a skill pool is turned into a belief about the match urn the team drew, $\omega_H$ and $\omega_A$:

$$
\omega_H(j) = \sum_{s} \pi_H(s) \thinspace W_{s j}, \qquad \omega_A(k) = \sum_{s} \pi_A(s) \thinspace W_{s k}
$$

The new beliefs, before they are scaled to add up to 1, are then

$$
\pi_H'(s) \propto \pi_H(s) \sum_{j} W_{s j} \sum_{k} \Lambda_{j k} \thinspace \omega_A(k), \qquad
\pi_A'(s) \propto \pi_A(s) \sum_{k} W_{s k} \sum_{j} \Lambda_{j k} \thinspace \omega_H(j)
$$

This is the sum of section 5.6 taken in another order, so the result is the same.

<!-- check A.2 start -->
As a check, a simulated match was also computed without the shortcuts of this appendix, with every match urn and every pair of skill pools. The probabilities differ by less than $10^{-8}$ of the largest one.
<!-- check A.2 end -->

The last step is the drift of section 5.7. The probability of a change of a certain size is the same wherever on the scale it happens, except near the ends. The new belief is therefore the old one smoothed with a fixed bell shape, which takes little time. For ten seasons, 3,800 matches, all of this takes less than a second on an ordinary computer.

## A.3 The predictions

Every prediction of chapter 6 is an average over pairs of match urns, $\sum_{j, k} \omega(j, k) \thinspace Q_{j k}$, where $Q$ is what chapter 4 gives when the match urns are known. This $Q$ does not depend on the teams. It is therefore computed once, with a table for each number of shots, for the xG of a shot in each game state and for each result. After that, a prediction only needs the weights $\omega_H = \pi_H W$ and $\omega_A = \pi_A W$, with $W$ from A.1.

The match is followed shot by shot for all pairs of match urns at the same time. Goal differences beyond 7 are counted as 7 when shots are counted, beyond 10 as 10 for the time in each game state, and beyond 15 as 15 for the result, since what matters is who leads. All the tables together take less than half a second to compute for one set of parameters.
