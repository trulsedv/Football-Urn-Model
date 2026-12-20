# Appendix A. Computation

> **Draft, not verified.** A.1 and A.2 are ready for review. A.3 is a draft. See the status table in [README.md](README.md).

This appendix shows how the inference of chapter 5 and the predictions of chapter 6 are computed. It adds nothing to the maths. It only shows how to get the same numbers without doing the same work many times.

## A.1 The lookup table

Everything the inference needs from chapter 4 fits in two tables. They depend on the parameters and not on the teams, so they are computed once and used for every match, until the parameters change.

The first table holds $\ell_H(u \mid j, k)$ and $\ell_A(u \mid j, k)$ of section 5.2, for every pair of match urns and every value $u$ that the urns can give (section 5.5). With the rough-fit parameters of appendix B.1, that is 183 times 183 pairs of match urns and 862 values. Pairs of match urns that would tie for ever have probability 0 for every shot.

The second table, $W$, holds the probability of every match urn for every skill pool, $W_{s j} = h(j \mid s, M_s, M_u)$ from section 4.3. It has a row for each number of red balls in the skill pool and a column for each number in the match urn.

## A.2 One match

For each shot, the two neighbours of its xG are looked up in the first table and weighted as in section 5.5. Multiplying over the shots gives a table $\Lambda$ with the likelihood of the match for every pair of match urns, $\Lambda_{j k} = L(D \mid j, k)$. The product of many small numbers becomes too small for a computer, so the logarithms are added instead, and $\Lambda$ is scaled so that its largest number is 1. The scale does not matter, since the beliefs are scaled to add up to 1 in the end.

Section 5.6 writes the update as a sum over every pair of skill pools, which with 1501 possible skills for each team is more than two million pairs. That is not needed. What a team's belief says about its match urn is found first, by treating the beliefs as rows of numbers and multiplying by $W$:

$$
\omega_H = \pi_H W, \qquad \omega_A = \pi_A W
$$

The new beliefs are then, up to the scale,

$$
\pi_H'(s) \propto \pi_H(s) \sum_{j} W_{s j} \sum_{k} \Lambda_{j k} \thinspace \omega_A(k), \qquad
\pi_A'(s) \propto \pi_A(s) \sum_{k} W_{s k} \sum_{j} \Lambda_{j k} \thinspace \omega_H(j)
$$

This is the sum of section 5.6 in another order, so the result is the same. Computed both ways for a simulated match, the probabilities differ by less than $10^{-15}$. Three seasons, 1140 matches, take about 4 seconds on an ordinary computer.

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
