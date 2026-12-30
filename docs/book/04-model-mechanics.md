# 4. Model mechanics

> **Done.** See the status table in [README.md](README.md).

This chapter describes the model as a game: a football match played with urns and red and white balls. Chance enters only when balls are drawn, so a match can be played by hand.

Sections 4.1 and 4.2 give the rules and the number of balls to use. Sections 4.3 to 4.8 work out what the rules lead to, such as how many shots to expect and how probable each result is, and section 4.9 checks those formulas against simulated matches.

## 4.1 How to play

A team's skill is the number of red balls in its *skill pool*. The more red balls, the better the team.

Before the match, each team draws balls from its skill pool into a *match urn*. This is the team's form on the day: a good team usually draws many red balls, but not always. The home team then adds a few extra red balls from a box of spare balls, which is its home advantage.

The match is played in rounds, and each round goes like this:

1. Draw one ball from the *tempo urn*, which both teams share, and put it back. If it is white, there is no shot and the round is over. If it is red, there is a shot.
2. To decide who shoots, each team draws balls from its match urn. A team that leads the match draws a few balls fewer than the other. The team with more red balls shoots and the other team defends. If they have equally many, they put the balls back and draw again. All the balls are put back.
3. To decide what kind of chance it is, draw one ball from the *chance urn*, which both teams share, and put it back. If it is red, the shot is a *big chance*, otherwise it is an ordinary chance. If the shooting team leads the match, a few extra red balls are in the chance urn during this draw.
4. To decide how good the chance is, both teams draw again from their match urns, count the red balls and put all the balls back. The *shot urn* is then filled from the box. It always gets the same number of balls. A few of them are red, and one more is red for each red ball the shooting team drew more than the defending team. The rest are white, and there is always at least one white ball. Big chances have their own shot urn, with a larger share of red balls to begin with.
5. Draw one ball from the shot urn. If it is red, the shot is a goal. The shot urn is then emptied back into the box.

The share of red balls in the shot urn is the probability of a goal. In football this is called the shot's expected goals, or *xG*.

Each team uses the same match urn when it attacks and when it defends, so both its skill and its home advantage count in both roles.

The rules take the *game state* into account, that is, whether the home team leads, the score is level or the away team leads. Appendix B.2 shows why: in the Premier League, the team in the lead takes fewer of the shots, but its shots are better. Drawing fewer balls gives the leading team fewer shots, and the extra red balls in the chance urn give it more big chances.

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
| Balls each team draws to decide who shoots | $K_s$ | 6 |
| Balls fewer for the team in the lead | $K_L$ | 1 |
| Balls in the chance urn | $M_c$ | 10 |
| Red balls among them | $m_c$ | 1 |
| Extra red balls when the shooting team leads | $x_L$ | 1 |
| Balls the shooting team draws to decide how good the chance is | $K_a$ | 5 |
| Balls the defending team draws against it | $K_d$ | 1 |
| Balls in the shot urn for an ordinary chance | $X_o$ | 25 |
| Red balls among them to begin with | $x_o$ | 1 |
| Balls in the shot urn for a big chance | $X_b$ | 20 |
| Red balls among them to begin with | $x_b$ | 8 |
<!-- table 4.2 end -->

A capital letter counts balls, and the same small letter counts the red ones among them, except for the rounds $n$.

The parameters must keep these limits, so that the game works as section 4.1 describes:

- No draw takes more balls than its urn holds: $M_u \le M_s$, and $K_s$, $K_a$ and $K_d$ are at most $M_u$.
- The leading team still draws at least one ball: $K_L < K_s$.
- The chance urn and both shot urns begin with at least one red and one white ball: $1 \le m_c < M_c$, $1 \le x_o < X_o$ and $1 \le x_b < X_b$.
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

Every round has the same probability of a shot, $p_t = m_t / M_t$, whoever is playing and whatever the score. The number of shots $N$ in a match therefore follows the binomial distribution:

$$
P(N = i) = \binom{n}{i} \thinspace p_t^i (1 - p_t)^{n - i}
$$

- Mean: $n p_t$
- Variance: $n p_t (1 - p_t)$
- Skewness: $\dfrac{1 - 2p_t}{\sqrt{n p_t (1 - p_t)}}$

## 4.5 Who shoots

Let $K_H$ and $K_A$ be the balls the home and the away team draw. A team that leads draws $K_s - K_L$ balls, and otherwise a team draws $K_s$. The probability that the home team gets $i$ red balls and the away team $j$ is

$$
P_s(i, j) = h(i \mid m_H, M_H, K_H) \thinspace h(j \mid m_A, M_A, K_A)
$$

Ties are drawn again, so only the draws with $i \ne j$ count. The home team takes the shot with probability

$$
q = \frac{\sum_{i > j} P_s(i, j)}{\sum_{i \ne j} P_s(i, j)}
$$

This gives three values of $q$, one for each game state. Where it matters which one is meant, they are written $q_g$, where the game state $g$ is $1$ when the home team leads, $0$ when the score is level and $-1$ when the away team leads.

At a level score, the teams would tie for ever if both match urns held only red balls, or only white balls. If that happens, the match urns are filled again before the match starts. With real parameters it practically never does.

As long as the game state stays the same, $q$ is the same for every shot, and the number of home shots $N_H$ among $N$ shots is binomial too. The home share of these shots, $S = N_H / N$, then has

- Mean: $q$
- Variance: $q(1 - q) / N$
- Skewness: $\dfrac{1 - 2q}{\sqrt{N q (1 - q)}}$

Over a whole match, $q$ changes when a team takes or loses the lead. Appendix B.1 gives the three numbers for that case.

## 4.6 Ordinary or big chance

The shot is a big chance if the ball from the chance urn is red. The probability is the red share of the chance urn, which depends on whether the shooting team leads:

$$
c = \frac{m_c}{M_c} \thinspace \text{ if it does not lead}, \qquad
c = \frac{m_c + x_L}{M_c + x_L} \thinspace \text{ if it leads}
$$

This probability does not depend on the teams' skill. Skill decides who gets the chance and how good it is, but not which kind it is.

## 4.7 How good the chance is

The xG of a shot is the red share of its shot urn. The shot urn holds $X$ balls, and $x$ of them are red to begin with, where $X$ and $x$ stand for $X_o$ and $x_o$ in an ordinary chance and for $X_b$ and $x_b$ in a big chance. If the attacking team draws $k_a$ red balls out of $K_a$, and the defending team $k_d$ out of $K_d$, the attacking team's *surplus* is $\max(k_a - k_d, 0)$ red balls. The surplus is added to the red balls, but at most $X - 1$ balls can be red. The xG is therefore

$$
v(k_a, k_d) = \frac{\min\big(x + \max(k_a - k_d, 0), \thinspace X - 1\big)}{X}
$$

The lowest possible xG is $x / X$, when the attacking team has no surplus. Each red ball in the surplus raises the xG by the same step, $1 / X$, up to the highest possible, $(X - 1) / X$. For the same kind of chance, the same surplus therefore always gives the same xG, and a larger surplus never gives a lower one.

Let the attacking team's match urn hold $M_a$ balls, $m_a$ of them red, and the defending team's $M_d$ balls, $m_d$ of them red. The probability that the attacking team gets $i$ red balls and the defending team $j$ is

$$
P(i, j) = h(i \mid m_a, M_a, K_a) \thinspace h(j \mid m_d, M_d, K_d)
$$

Before the balls are drawn, the xG can take several values, depending on how many red balls each team gets. The average xG is the sum of these values, each multiplied by its probability. For one kind of chance, the xG has

- Mean: $\mu = \sum_{i, j} P(i, j) \thinspace v(i, j)$
- Variance: $\sigma^2 = \sum_{i, j} P(i, j) \thinspace \big(v(i, j) - \mu\big)^2$
- Skewness: $\sum_{i, j} P(i, j) \thinspace \big(v(i, j) - \mu\big)^3 / \sigma^3$

A shot is an ordinary chance with probability $1 - c$ and a big chance with probability $c$. With $\mu_o$ and $\mu_b$ for the means of the two kinds, the average xG of a shot is $(1 - c) \mu_o + c \mu_b$. It is different for the two teams, and higher for a team in the lead, because its $c$ is higher.

## 4.8 Goals and result

A shot is a goal with probability equal to its xG, whichever team takes it: in the model, no team is better than another at finishing the same chance.

A goal can change the game state, and with it the shots that follow, so the score has to be followed from shot to shot. In game state $g$, let $\bar{v}_{H,g}$ and $\bar{v}_{A,g}$ be the average xG of a home and an away shot (section 4.7). The next shot is then a home goal with probability $a_g$ and an away goal with probability $b_g$:

$$
a_g = q_g \thinspace \bar{v}_{H,g}, \qquad b_g = (1 - q_g) \thinspace \bar{v}_{A,g}
$$

Let $D_i(d)$ be the probability that the home team is $d$ goals ahead after $i$ shots, where $d$ is negative if it is behind. Every match starts at $D_0(0) = 1$. There are three ways to be $d$ goals ahead after the next shot: the difference was already $d$ and there was no goal, it was $d - 1$ and the home team scored, or it was $d + 1$ and the away team scored. Adding them up gives

$$
D_{i+1}(d) = \big(1 - a_{g(d)} - b_{g(d)}\big) D_i(d) + a_{g(d-1)} \thinspace D_i(d - 1) + b_{g(d+1)} \thinspace D_i(d + 1)
$$

where $g(d)$ is the game state when the home team is $d$ goals ahead.

The match ends after $N$ shots, and section 4.4 gives the probability of each $N$. The probabilities of a home win and a draw are therefore

$$
P(\text{home win}) = \sum_i P(N = i) \sum_{d > 0} D_i(d), \qquad
P(\text{draw}) = \sum_i P(N = i) \thinspace D_i(0)
$$

The remaining probability is that of an away win.

## 4.9 Checking the formulas

To check the formulas, a computer played matches by the rules of section 4.1 with the example values of section 4.2. It played nine matchups 40,000 times each: the two teams together have low, middle or high strength, and the home team is weaker than, equal to or stronger than the away team.

The figure shows the simulated matches next to the formulas. The formulas are averaged over all the match urns the two teams could draw, as explained in appendix B.1. The bars show how far a simulated value can be expected to miss by chance, so about 95% of the formulas should lie inside them.

![Formulas against simulated matches for nine matchups](figures/4-formulas-and-simulation.png)

<!-- table 4.9 start -->
The formula lies inside the bars for 178 of the 189 values, 94%, as expected from chance alone.
<!-- table 4.9 end -->

The formulas therefore agree with the rules. The panels for the number of shots look worse than the rest only because their axes cover a very small range: the formula gives a mean of exactly 25 shots in every matchup, so luck is all the panel shows.

The check does not say whether the model looks like real football, since the parameters are only examples. Appendix B.3 compares the model with the Premier League.
