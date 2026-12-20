# Appendix A. Computation

> **Draft, not verified.** A.1 and A.2 are ready for review. A.3 is a draft. See the status table in [README.md](README.md).

This appendix shows how the inference of chapter 5 and the predictions of chapter 6 are computed. It adds nothing to the model. It only shows how to get the same numbers without doing the same work many times.

## A.1 The lookup tables

Everything the inference needs from chapter 4 fits in two lookup tables. They depend on the parameters and not on the teams, so they are computed once and used for every match, until the parameters change.

The first table holds the probability of every shot: $\ell_H(u \mid j, k)$ and $\ell_A(u \mid j, k)$ of section 5.2, for every pair of match urns and every xG value $u$ that the urns can give. With the rough-fit parameters of appendix B.1, that is 183 times 183 pairs of match urns and 862 values. Pairs of match urns that would tie for ever get probability 0 for every shot.

The second table, $W$, holds the probability of every match urn for every skill pool, $W_{s j} = h(j \mid s, M_s, M_u)$ from section 4.3. It has a row for each number of red balls in the skill pool, $s$, and a column for each number in the match urn, $j$.

## A.2 One match

The first step is the likelihood of the match for every pair of match urns, $\Lambda_{j k} = L(D \mid j, k)$. Each shot's probability is found in the first table, weighted between two xG values as in section 5.5, and the shots are multiplied together. The product of many small numbers can become too small for a computer to store, so the logarithms are added instead, and $\Lambda$ is scaled so that its largest number is 1. This scaling does no harm, since the beliefs are scaled to add up to 1 in the end.

The next step is the update. Section 5.6 writes it as a sum over every pair of skill pools, and with 1501 possible skills for each team, that is more than two million pairs. There is a shorter way. First, each belief about a skill pool is turned into a belief about the match urn the team drew, $\omega_H$ and $\omega_A$:

$$
\omega_H(j) = \sum_{s} \pi_H(s) \thinspace W_{s j}, \qquad \omega_A(k) = \sum_{s} \pi_A(s) \thinspace W_{s k}
$$

The new beliefs, before they are scaled to add up to 1, are then

$$
\pi_H'(s) \propto \pi_H(s) \sum_{j} W_{s j} \sum_{k} \Lambda_{j k} \thinspace \omega_A(k), \qquad
\pi_A'(s) \propto \pi_A(s) \sum_{k} W_{s k} \sum_{j} \Lambda_{j k} \thinspace \omega_H(j)
$$

This is the sum of section 5.6 taken in another order, so the result is the same. As a check, both ways were computed for a simulated match, and the probabilities differ by less than $10^{-15}$.

The last step is the drift of section 5.7, where $G$ is also computed once and kept as a table. For three seasons, 1140 matches, all of this takes about 4 seconds on an ordinary computer.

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
