# 4. Model mechanics

> **Draft, not verified.** The claims in this chapter are not yet backed by figures or tables from the code. See the status table in [README.md](README.md).

This chapter shows how to play a football match with urns and red and white balls. Chance enters only when balls are drawn, so a match can be played by hand.

Sections 4.1 and 4.2 are the whole game: the rules, and how many balls to use. Sections 4.3 to 4.7 work out what the rules lead to, such as how many shots and goals to expect. Section 4.8 checks those formulas against simulated matches.

## 4.1 How to play

A team's skill is the number of red balls in its **skill pool**. The more red balls, the better the team.

**Before the match.** Each team draws balls from its skill pool into a **match urn**. This is the team's form on the day: a good team usually draws many red balls, but not always. The home team then adds a few extra red balls, which is its home advantage.

**The match** is played in rounds. Each round has up to four steps:

1. **Is there a shot?** Draw one ball from the **tempo urn**, which both teams share. Red is a shot. White ends the round.
2. **Who shoots?** Each team draws a few balls from its match urn. The team with more red balls shoots, and the other team defends. If they are equal, put the balls back and draw again. If the shooting team won by a clear margin, the shot is a **big chance**. Otherwise it is an ordinary chance. Put all the balls back.
3. **How good is the chance?** The shooting team draws new balls from its match urn, and so does the defending team. Each red ball the defending team draws removes one red ball from the shooting team's draw, as long as there are any left. The shooting team's remaining balls go into an empty **shot urn**, together with a fixed set of marked balls. There is one set for ordinary chances, and one with a larger share of red for big chances.
4. **Is it a goal?** Draw one ball from the shot urn. Red is a goal. Then take out the marked balls, and put all the other balls back into the match urns they came from.

The share of red balls in the shot urn is the probability of a goal. In football this is called the shot's expected goals, or **xG**.

**After the match**, the team with more goals has won. The home team's extra balls are taken out, and the rest go back into the skill pools. Before the next match, red balls in a skill pool may be swapped for white ones, or the other way round, if a team has become worse or better.

**One round, as an example.** The ball from the tempo urn is red, so there is a shot. The home team draws 2 red balls out of 3 and the away team 1 out of 3, so the home team shoots. It won by only one ball, so this is an ordinary chance. The home team now draws 5 balls, 2 of them red. The away team draws 1 ball, and it is red, so one of the home team's red balls is removed. Left are 4 balls, 1 of them red. They go into the shot urn with the 21 marked balls for an ordinary chance, 1 of them red. The shot urn now holds 25 balls, 2 of them red, so the xG is 2/25 = 0.08. The ball drawn from it is white: no goal.

## 4.2 The set-up

These numbers are chosen once and are the same for every match. The example values are good enough to play with, but were chosen by hand. Chapter 8 fits them to real football.

<!-- table 4.2 start -->
**The set-up**

| What it is | Symbol | Example |
| --- | --- | ---: |
| Balls in a skill pool | $M_s$ | 100 |
| Balls drawn from the skill pool into a match urn | $M_u$ | 20 |
| Extra red balls for the home team, at least 1 | $x_H$ | 1 |
| Rounds in a match | $n$ | 100 |
| Balls in the tempo urn | $M_t$ | 4 |
| Red balls among them | $m_t$ | 1 |
| Balls each team draws to decide who shoots | $K_s$ | 3 |
| How many more red balls than the other team make a big chance | $b$ | 2 |
| Balls the shooting team draws for the shot urn | $K_a$ | 5 |
| Balls the defending team draws against them | $K_d$ | 1 |
| Marked balls for an ordinary chance | $X_o$ | 21 |
| Red balls among them | $x_o$ | 1 |
| Marked balls for a big chance | $X_b$ | 20 |
| Red balls among them | $x_b$ | 8 |
<!-- table 4.2 end -->

Only one number differs between teams: $m_s$, the red balls in the skill pool. With these example values, a weak team could have 10 and a strong team 25.

In the table, capital letters count balls, and the same small letter counts the red ones among them. The exceptions are the rounds $n$ and the margin $b$.

## 4.3 Form on the day

The rest of the chapter describes each step by three numbers. The **mean** is the average over many matches. The **variance** says how much the value varies around the mean; its square root is the standard deviation. The **skewness** says how lopsided the variation is, and is positive when a few values lie far above the rest.

Most steps draw several balls at once and count the red ones. If $K$ balls are drawn from an urn with $M$ balls, $m$ of them red, the probability of getting exactly $i$ red balls is the number of ways to do so, divided by the number of ways to draw any $K$ balls:

$$
h(i \mid m, M, K) = \frac{\binom{m}{i}\binom{M - m}{K - i}}{\binom{M}{K}}
$$

This is the hypergeometric distribution. A team's match urn is such a draw: the probability of $i$ red balls is $h(i \mid m_s, M_s, M_u)$. With $p_s = m_s / M_s$, the red share of the skill pool, the number of red balls drawn has

- Mean: $M_u p_s$
- Variance: $M_u p_s (1 - p_s) \dfrac{M_s - M_u}{M_s - 1}$
- Skewness: $\dfrac{(M_s - 2 m_s)(M_s - 2 M_u)\sqrt{M_s - 1}}{(M_s - 2)\sqrt{M_u m_s (M_s - m_s)(M_s - M_u)}}$

The home team's extra balls raise its mean by $x_H$ and change nothing else.

From here on, the match urns are taken as drawn. The home team's holds $M_H = M_u + x_H$ balls, $m_H$ of them red, and the away team's $M_A = M_u$ balls, $m_A$ of them red.

## 4.4 Number of shots

Every round has the same probability of a shot, $p_t = m_t / M_t$, whoever is playing. The number of shots $N$ in a match therefore follows the binomial distribution, like the number of heads when a coin is tossed $n$ times:

$$
P(N = i) = \binom{n}{i} \thinspace p_t^i (1 - p_t)^{n - i}
$$

- Mean: $n p_t$
- Variance: $n p_t (1 - p_t)$
- Skewness: $\dfrac{1 - 2p_t}{\sqrt{n p_t (1 - p_t)}}$

## 4.5 Who shoots

The probability that the home team draws $i$ red balls and the away team $j$ is

$$
P_s(i, j) = h(i \mid m_H, M_H, K_s) \thinspace h(j \mid m_A, M_A, K_s)
$$

Ties are drawn again, so only the draws with $i \ne j$ count. Among those, $q$ is the share in which the home team has more and takes the shot. $\beta_H$ and $\beta_A$ are the shares in which the home or the away team wins by at least $b$ and gets a big chance:

$$
q = \frac{\sum_{i > j} P_s(i, j)}{\sum_{i \ne j} P_s(i, j)}, \qquad
\beta_H = \frac{\sum_{i - j \ge b} P_s(i, j)}{\sum_{i \ne j} P_s(i, j)}, \qquad
\beta_A = \frac{\sum_{j - i \ge b} P_s(i, j)}{\sum_{i \ne j} P_s(i, j)}
$$

The draws could be tied for ever if both match urns held nothing but red balls, or nothing but white balls ($x_H=0$). This is so unlikely that the model ignores it.

Every shot in the match has the same probability $q$ of being the home team's. Its number of shots $N_H$ out of $N$ is therefore binomial. In a match with at least one shot, the home share of shots, $S = N_H / N$, has

- Mean: $q$
- Variance: $q(1 - q) / N$
- Skewness: $\dfrac{1 - 2q}{\sqrt{N q (1 - q)}}$

## 4.6 How good the chance is

**The xG of one shot.** The attacking team draws $k_a$ red balls out of $K_a$, and the defending team $k_d$ out of $K_d$. The number of red balls removed is the smaller of the two, $c = \min(k_a, k_d)$. The marked set adds $X$ balls, $x$ of them red: $X_o$ and $x_o$ for an ordinary chance, $X_b$ and $x_b$ for a big chance. The shot's xG is the red share of the shot urn:

$$
g(k_a, k_d) = \frac{x + k_a - c}{X + K_a - c}
$$

In the example of section 4.1, $k_a = 2$ and $k_d = 1$, so $c = 1$ and the xG is $g(2, 1) = (1 + 2 - 1)/(21 + 5 - 1) = 0.08$.

**The average xG.** Before the balls are drawn, the xG is not known, since it depends on how many red balls each team gets. With the subscripts $a$ and $d$ for the match urns of the attacking and the defending team, the probability that the attacking team gets $i$ red balls and the defending team $j$ is

$$
P(i, j) = h(i \mid m_a, M_a, K_a) \thinspace h(j \mid m_d, M_d, K_d)
$$

The average xG, $\mu$, is found by taking the xG of every possible pair of draws, multiplying it by the probability of that pair, and adding it all up. It is the xG to expect from a chance before the balls are drawn. The variance $\sigma^2$ and the skewness say how the xG of single shots spreads around that average:

- Mean (the average xG): $\mu = \sum_{i, j} P(i, j) \thinspace g(i, j)$
- Variance: $\sigma^2 = \sum_{i, j} P(i, j) \thinspace \big(g(i, j) - \mu\big)^2$
- Skewness: $\sum_{i, j} P(i, j) \thinspace \big(g(i, j) - \mu\big)^3 / \sigma^3$

These are worked out separately for ordinary and big chances, and for each team as the attacker, so a match has four average xG values.

Two things follow from the rules. A team's red balls count both when it attacks and when it defends, and so does the home advantage. And since a goal depends only on the shot urn, no team is better than another at finishing the same chance.

## 4.7 Goals and result

Each shot is a goal with probability equal to its xG. If the home team's shots have the values $\text{xG}_1, \text{xG}_2, \dots$, its number of goals $G_H$ has

- Mean: $\sum_j \text{xG}_j$
- Variance: $V = \sum_j \text{xG}_j (1 - \text{xG}_j)$
- Skewness: $\sum_j \text{xG}_j (1 - \text{xG}_j)(1 - 2 \thinspace \text{xG}_j) \thinspace / \thinspace V^{3/2}$

The same holds for the away team's goals $G_A$ and its shots. Once the xG of every shot is known, the two teams' goals do not affect each other, so the probabilities of the results are

$$
P(\text{home win}) = \sum_{i > j} P(G_H = i) \thinspace P(G_A = j), \qquad
P(\text{draw}) = \sum_i P(G_H = i) \thinspace P(G_A = i)
$$

and the rest is the probability of an away win.

## 4.8 Do the formulas match the rules?

To check the formulas, a computer played nine kinds of matchup 40,000 times each by the rules of section 4.1, with the example values of section 4.2. The two teams together are of low, middle or high strength, and the home team is weaker than, equal to or stronger than the away team.

The figure puts the simulated matches next to the formulas, which are averaged over all the match urns the two teams could draw (appendix B.4). The bars show how far a simulated value can be expected to miss by chance. The formula should lie inside them about 95% of the time. Each panel has its own scale: the shots in the top row look scattered only because that scale is very fine.

![Formulas against simulated matches for nine matchups](figures/4-formulas-and-simulation.png)

<!-- table 4.8 start -->
The formula lies inside the bars for 154 of the 162 values, 95%, which is what chance alone would give.
<!-- table 4.8 end -->

This shows that the formulas are right, not that the model looks like real football. Appendix B.1 makes that comparison.
