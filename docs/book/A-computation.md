# Appendix A. Computation

> **Draft.** A.1 and A.2 are done. A.3 belongs to chapter 6. See the status table in [README.md](README.md).

This appendix shows how the inference of chapter 5 and the predictions of chapter 6 are computed. It adds nothing to the model. It only shows how to get the same numbers without doing the same work many times.

## A.1 The lookup tables

Everything the inference needs from chapter 4 fits in three lookup tables. They depend on the parameters and not on the matches, so they are computed once and used for every match, until the parameters change.

The first two are for shots, and have one number for every pair of match urns. One holds the probability $q_g$ that the home team shoots, for each of the three game states. The other holds the probability of each surplus of red balls, from 0 to $K_a$, for a home and for an away shot. The xG of a shot then only decides how much each surplus counts. That follows from section 5.5, and is the same for every pair of match urns.

The third table, $W$, holds the probability of every match urn for every skill pool, $W_{s j} = h(j \mid s, M_s, M_u)$ from section 4.3. It has a row for each number of red balls in the skill pool, $s$, and a column for each number in the match urn, $j$.

Not every match urn is needed. Numbers of red balls that no team could draw with a probability above $10^{-9}$ are left out. Among the rest, two neighbouring numbers give nearly the same result, since everything changes smoothly from one to the next. It is therefore enough to use some of them, a third of a standard deviation of the draw apart, and let each count for its neighbours too. With the rough-fit parameters of appendix B.3, this means every third number.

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

The last step is the drift of section 5.7. The probability of a change of a certain size is the same wherever on the scale it happens, except near the ends. The new belief is therefore the old one smoothed with a fixed bell shape, which takes little time. For ten seasons, 3,800 matches, all of this takes about 5 seconds on an ordinary computer.

## A.3 The predictions

The predictions of chapter 6 use the same tables. The weights of section 6.1 are the vectors
$\omega_H = \pi_H^\mathsf{T} W$ and $\omega_A = \pi_A^\mathsf{T} W$, and every prediction has the form

$$
\frac{\omega_H\, Q\, \omega_A^\mathsf{T}}{\omega_H\, I'\, \omega_A^\mathsf{T}}
$$

where $Q$ holds one number for each pair of match urns and $I'$ is a matrix of ones. Both are zero in the all-red
cell. The denominator is then the total weight of the pairs that count, so the quotient is the mixture over the scaled
weights $\omega(j, k)$ of section 6.1. For a shot count, $Q$ holds the binomial
probabilities of section 6.2; for the xG of a shot, $\ell_H(v \mid j, k)$ in the numerator and $q(j, k)$ in the
denominator in place of $I'$ (section 6.3); for a result, its probability given the match urns (section 6.4). These
entries depend only on the parameters, so they are tabulated with the lookup table and reused for every match.
