# 4. Model mechanics

This chapter describes the model as a game: a football match played with urns and red and white balls. Chance enters only when balls are drawn, so a match can be played by hand.

Sections 4.1 and 4.2 give the rules and the number of balls to use. Sections 4.3 to 4.7 work out what the rules lead to, such as how many shots and goals to expect, and section 4.8 checks those formulas against simulated matches.

## 4.1 How to play

A team's skill is the number of red balls in its *skill pool*. The more red balls, the better the team.

Before the match, each team draws balls from its skill pool into a *match urn*. This is the team's form on the day: a good team usually draws many red balls, but not always. The home team then adds a few extra red balls from a box of spare balls, which is its home advantage.

The match is played in rounds, and each round goes like this:

1. Draw one ball from the *tempo urn*, which both teams share, and put it back. If it is white, there is no shot and the round is over. If it is red, there is a shot.
2. To decide who shoots, each team draws a few balls from its match urn. The team with more red balls shoots and the other team defends. If they have equally many, they put the balls back and draw again. If the shooting team wins by a clear margin, the shot is a *big chance*, otherwise it is an ordinary chance. All the balls are put back.
3. To decide how good the chance is, both teams draw again from their match urns, count the red balls and put all the balls back. The *shot urn* is then filled from the box. It always gets the same number of balls. A few of them are red, and one more is red for each red ball the shooting team drew more than the defending team. The rest are white, and there is always at least one white ball. Big chances have their own shot urn, with a larger share of red balls to begin with.
4. Draw one ball from the shot urn. If it is red, the shot is a goal. The shot urn is then emptied back into the box.

The share of red balls in the shot urn is the probability of a goal. In football this is called the shot's expected goals, or *xG*.

Each team uses the same match urn when it attacks and when it defends, so both its skill and its home advantage count in both roles.

The team with more goals wins. After the match, the home team's extra balls go back into the box and the rest go back into the skill pools. If a team has become better or worse, some of the balls in its skill pool are then swapped for balls of the other colour from the box.

## 4.2 The number of balls

The numbers below are the parameters of the model. They are the same whichever teams play. The example values were chosen by hand; chapter 8 fits the parameters to real football.

<!-- table 4.2 start -->
**The parameters, with example values**

| Parameter | Symbol | Example |
| --- | --- | ---: |
| Balls in a skill pool | $M_s$ | 100 |
| Balls drawn from the skill pool into a match urn | $M_u$ | 20 |
| Extra red balls for the home team | $x_H$ | 1 |
| Rounds in a match | $n$ | 100 |
| Balls in the tempo urn | $M_t$ | 4 |
| Red balls among them | $m_t$ | 1 |
| Balls each team draws to decide who shoots | $K_s$ | 3 |
| Red balls the shooting team must win by for a big chance | $b$ | 2 |
| Balls the shooting team draws to decide how good the chance is | $K_a$ | 5 |
| Balls the defending team draws against it | $K_d$ | 1 |
| Balls in the shot urn for an ordinary chance | $X_o$ | 25 |
| Red balls among them to begin with | $x_o$ | 1 |
| Balls in the shot urn for a big chance | $X_b$ | 20 |
| Red balls among them to begin with | $x_b$ | 8 |
<!-- table 4.2 end -->

A capital letter counts balls, and the same small letter counts the red ones among them, except for the rounds $n$ and the margin $b$.

The parameters must keep these limits, so that the game works as section 4.1 describes:

- No draw takes more balls than its urn holds: $M_u \le M_s$, and $K_s$, $K_a$ and $K_d$ are at most $M_u$.
- The margin can be reached: $1 \le b \le K_s$.
- Both shot urns begin with at least one red and one white ball: $1 \le x_o < X_o$ and $1 \le x_b < X_b$.
- A big chance begins with the larger share of red balls: $x_o / X_o < x_b / X_b$.

What differs between teams is their skill, $m_s$, the number of red balls among the $M_s$ in the skill pool. With the example values, a weak team could have 10 and a strong team 25.

## 4.3 Form on the day

From here on, each step is described by three numbers. The *mean* is the average if the step is repeated many times. The *variance* measures how much the outcome varies around the mean; its square root is the standard deviation. The *skewness* measures how lopsided that variation is, and is positive when a few outcomes lie far above the rest.

Several of the steps draw a number of balls at once and count the red ones. If $K$ balls are drawn from an urn with $M$ balls, $m$ of them red, the number of red balls drawn follows the hypergeometric distribution. The probability of exactly $i$ red balls is the number of ways to draw them, divided by the number of ways to draw any $K$ balls:

$$
h(i \mid m, M, K) = \frac{\binom{m}{i}\binom{M - m}{K - i}}{\binom{M}{K}}
$$

Filling the match urn is such a draw, with probability $h(i \mid m_s, M_s, M_u)$ of getting $i$ red balls. Writing $p_s = m_s / M_s$ for the red share of the skill pool, the number of red balls has

- Mean: $M_u p_s$
- Variance: $M_u p_s (1 - p_s) \dfrac{M_s - M_u}{M_s - 1}$
- Skewness: $\dfrac{(M_s - 2 m_s)(M_s - 2 M_u)\sqrt{M_s - 1}}{(M_s - 2)\sqrt{M_u m_s (M_s - m_s)(M_s - M_u)}}$

The home team's extra balls raise its mean by $x_H$ and change nothing else.

The sections below describe the rest of the match once the match urns are filled. The home team's match urn then holds $M_H = M_u + x_H$ balls, $m_H$ of them red, and the away team's holds $M_A = M_u$ balls, $m_A$ of them red.

## 4.4 Number of shots

Every round has the same probability of a shot, $p_t = m_t / M_t$, whoever is playing. The number of shots $N$ in a match therefore follows the binomial distribution:

$$
P(N = i) = \binom{n}{i} \thinspace p_t^i (1 - p_t)^{n - i}
$$

- Mean: $n p_t$
- Variance: $n p_t (1 - p_t)$
- Skewness: $\dfrac{1 - 2p_t}{\sqrt{n p_t (1 - p_t)}}$

## 4.5 Who shoots

When the teams draw $K_s$ balls each, the probability that the home team gets $i$ red balls and the away team $j$ is

$$
P_s(i, j) = h(i \mid m_H, M_H, K_s) \thinspace h(j \mid m_A, M_A, K_s)
$$

Ties are drawn again, so only the draws with $i \ne j$ count. The home team takes the shot with probability $q$. The shot is a big chance for the home team with probability $\beta_H$, and a big chance for the away team with probability $\beta_A$:

$$
q = \frac{\sum_{i > j} P_s(i, j)}{\sum_{i \ne j} P_s(i, j)}, \qquad
\beta_H = \frac{\sum_{i - j \ge b} P_s(i, j)}{\sum_{i \ne j} P_s(i, j)}, \qquad
\beta_A = \frac{\sum_{j - i \ge b} P_s(i, j)}{\sum_{i \ne j} P_s(i, j)}
$$

The teams would tie for ever if both match urns held only red balls, or only white balls, which can happen if the home team gets no extra red balls ($x_H = 0$). The model ignores both cases.

Since $q$ is the same for every shot in the match, the number of home shots $N_H$ among the $N$ shots is binomial too. In a match with at least one shot, the home share of shots, $S = N_H / N$, has

- Mean: $q$
- Variance: $q(1 - q) / N$
- Skewness: $\dfrac{1 - 2q}{\sqrt{N q (1 - q)}}$

## 4.6 How good the chance is

The xG of a shot is the red share of its shot urn. The shot urn holds $X$ balls, and $x$ of them are red to begin with, where $X$ and $x$ stand for $X_o$ and $x_o$ in an ordinary chance and for $X_b$ and $x_b$ in a big chance. If the attacking team draws $k_a$ red balls out of $K_a$, and the defending team $k_d$ out of $K_d$, the attacking team's surplus is $\max(k_a - k_d, 0)$ red balls. The surplus is added to the red balls, but at most $X - 1$ balls can be red. The xG is therefore

$$
g(k_a, k_d) = \frac{\min\big(x + \max(k_a - k_d, 0), \thinspace X - 1\big)}{X}
$$

The lowest possible xG is $x / X$, when the attacking team has no surplus. Each red ball in the surplus raises the xG by the same step, $1 / X$, up to the highest possible, $(X - 1) / X$. For the same kind of chance, the same surplus therefore always gives the same xG, and a larger surplus never gives a lower one.

Let the attacking team's match urn hold $M_a$ balls, $m_a$ of them red, and the defending team's $M_d$ balls, $m_d$ of them red. The probability that the attacking team gets $i$ red balls and the defending team $j$ is

$$
P(i, j) = h(i \mid m_a, M_a, K_a) \thinspace h(j \mid m_d, M_d, K_d)
$$

Before the balls are drawn, the xG can take several values, depending on how many red balls each team gets. The average xG, $\mu$, is the sum of these values, each multiplied by its probability. For one kind of chance, the xG has

- Mean: $\mu = \sum_{i, j} P(i, j) \thinspace g(i, j)$
- Variance: $\sigma^2 = \sum_{i, j} P(i, j) \thinspace \big(g(i, j) - \mu\big)^2$
- Skewness: $\sum_{i, j} P(i, j) \thinspace \big(g(i, j) - \mu\big)^3 / \sigma^3$

The average xG is different for the two teams, and for ordinary and big chances.

## 4.7 Goals and result

A shot is a goal with probability equal to its xG, whichever team takes it: in the model, no team is better than another at finishing the same chance. If the home team's shots have the values $\text{xG}_1, \text{xG}_2, \dots$, its number of goals $G_H$ has

- Mean: $\sum_j \text{xG}_j$
- Variance: $V = \sum_j \text{xG}_j (1 - \text{xG}_j)$
- Skewness: $\sum_j \text{xG}_j (1 - \text{xG}_j)(1 - 2 \thinspace \text{xG}_j) \thinspace / \thinspace V^{3/2}$

The away team's goals $G_A$ follow in the same way from its own shots. Once the xG of every shot is known, the goals of one team say nothing about the goals of the other. The probabilities of a home win and a draw are then found by adding up the scores that give them:

$$
P(\text{home win}) = \sum_{i > j} P(G_H = i) \thinspace P(G_A = j), \qquad
P(\text{draw}) = \sum_i P(G_H = i) \thinspace P(G_A = i)
$$

The remaining probability is that of an away win.

## 4.8 Checking the formulas

To check the formulas, a computer played matches by the rules of section 4.1 with the example values of section 4.2. It played nine matchups 40,000 times each: the two teams together have low, middle or high strength, and the home team is weaker than, equal to or stronger than the away team.

The figure shows the simulated matches next to the formulas. The formulas are averaged over all the match urns the two teams could draw, as explained in appendix B.4. The bars show how far a simulated value can be expected to miss by chance, so about 95% of the formulas should lie inside them.

![Formulas against simulated matches for nine matchups](figures/4-formulas-and-simulation.png)

<!-- table 4.8 start -->
The formula lies inside the bars for 182 of the 189 values, 96%, as expected from chance alone.
<!-- table 4.8 end -->

The number of shots seems to fit worse than the rest, but the gaps are only luck in the simulation. The formula gives a mean of exactly 25 shots in every matchup. The simulated means are averages over 40,000 matches, and since the number of shots varies from match to match with a standard deviation of 4.3, such an average still misses by about $4.3 / \sqrt{40000} \approx 0.02$ shots. The other quantities have the same kind of luck, but it is hidden by the much larger differences between the matchups. For shots there are no such differences, so luck is all the panel shows. Two of the nine means miss by as much as 0.06 shots. When those two matchups were played again with 400,000 new matches each, both means came within 0.002 of 25.

The formulas therefore agree with the rules. The check does not say whether the model looks like real football, since the parameters are only examples. Appendix B.1 compares the model with the Premier League.
