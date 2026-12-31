# 4. Model mechanics

This chapter describes the model as a game: a football match played with urns and red and white balls. Chance enters only when balls are drawn, so a match can be played by hand.

Sections 4.1 and 4.2 give the rules and the number of balls to use. Sections 4.3 to 4.8 work out what the rules lead to, such as how many shots to expect and how probable each result is, and section 4.9 checks those formulas against simulated matches.

## 4.1 How to play

A team's skill is the number of red balls in its *skill pool*. The more red balls, the better the team.

Before the match, each team draws balls from its skill pool into a *match urn*. This is the team's form on the day: a good team usually draws many red balls, but not always. The home team then adds a few extra red balls from a box of spare balls, which is its home advantage.

The match is played in rounds, and each round goes like this:

1. Draw one ball from the *tempo urn*, which both teams share, and put it back. If it is white, there is no shot and the round is over. If it is red, there is a shot.
2. To decide who shoots, each team draws balls from its match urn. A team that leads the match draws a few balls fewer than the other. The team with more red balls shoots and the other team defends. If they have equally many, they put the balls back and draw again. All the balls are put back.
3. Two *shot urns* are filled from the box, one for an ordinary chance and one for a *big chance*. They hold the same number of balls. To fill the first, draw balls one at a time from the *ordinary urn*, without putting them back, until the second white ball comes. The shot urn gets one red ball, and one more for each red ball that was drawn. The rest are white. Fill the other in the same way from the *big-chance urn*, which has fewer white balls, so that more red balls usually come before the second white one. All the drawn balls are put back.
4. To decide which shot urn is used, both teams draw again from their match urns, count the red balls and put all the balls back. The shooting team draws fewer balls than the defending team. If the shooting team still gets the most red balls, the shot is a big chance, and otherwise it is an ordinary chance. If the shooting team leads the match, the defending team draws a few balls fewer than it would otherwise.
5. Draw one ball from the chosen shot urn. If it is red, the shot is a goal. Both shot urns are then emptied back into the box.

The share of red balls in the shot urn is the probability of a goal. In football this is called the shot's expected goals, or *xG*.

Each team uses the same match urn when it attacks and when it defends, so both its skill and its home advantage count in both roles.

The rules take the *game state* into account, that is, whether the home team leads, the score is level or the away team leads. Appendix B.2 shows why: in the Premier League, the team in the lead takes fewer of the shots, but its shots are better. Drawing fewer balls to decide who shoots gives the leading team fewer shots, and the smaller draw of its opponent in step 4 gives it more big chances.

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
| Balls in a shot urn | $X$ | 20 |
| White balls in the ordinary urn | $w_o$ | 35 |
| White balls in the big-chance urn | $w_b$ | 4 |
| Balls the shooting team draws to choose between the shot urns | $K_a$ | 4 |
| Balls the defending team draws against it | $K_d$ | 10 |
| Balls fewer for the defending team if it is behind | $K_T$ | 2 |
<!-- table 4.2 end -->

A capital letter counts balls, and the same small letter counts the red ones among them, except for the rounds $n$. The two urns that chances are drawn from are described by their white balls, $w_o$ and $w_b$. Both hold $X - 2$ red balls, so that a shot urn with $X$ balls gets at least one white ball even if all the red balls are drawn.

The parameters must keep these limits, so that the game works as section 4.1 describes:

- No draw takes more balls than its urn holds: $M_u \le M_s$, and $K_s$, $K_a$ and $K_d$ are at most $M_u$.
- Every draw takes at least one ball, also when the score makes it smaller: $K_L < K_s$ and $K_T < K_d$.
- The big-chance urn has fewer white balls than the ordinary urn, and both have at least two: $2 \le w_b < w_o$.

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

The shot is a big chance if the attacking team draws more red balls than the defending team. Let the attacking team's match urn hold $M_a$ balls, $m_a$ of them red, and the defending team's $M_d$ balls, $m_d$ of them red. The attacking team draws $K_a$ balls. The defending team draws $K_d' = K_d$ balls, or $K_d' = K_d - K_T$ if the attacking team leads. The probability of a big chance adds up all the draws where the attacking team gets the most:

$$
c = \sum_{i > j} h(i \mid m_a, M_a, K_a) \thinspace h(j \mid m_d, M_d, K_d')
$$

It is different for the two teams and rises with the red balls in the attacking team's match urn. It is also higher for a team in the lead. Equal numbers of red balls give an ordinary chance, so nothing is drawn again here.

## 4.7 How good the chance is

The xG of a shot is the red share of its shot urn. If $r$ red balls are drawn before the second white one, the shot urn gets $r + 1$ red balls among its $X$ balls, and the xG is $v = (r + 1) / X$. The number $r$ can be anything from 0 to $X - 2$, so the xG can be any number of steps of $1 / X$ from $1 / X$ to $(X - 1) / X$, for both kinds of chance.

Take an urn with $w$ white balls and $X - 2$ red ones, where $w$ stands for $w_o$ or $w_b$. The balls come in a random order, and all the orders are equally probable. There are $\binom{X - 2 + w}{w}$ ways to place the white balls in it. If $r$ red balls come before the second white one, that ball has place $r + 2$. The first white ball is then in one of the $r + 1$ places before it, and the other $w - 2$ are among the last $X - 4 - r + w$ places. The probability is therefore

$$
P_w(r) = \frac{(r + 1) \binom{X - 4 - r + w}{w - 2}}{\binom{X - 2 + w}{w}}
$$

The fewer white balls there are, the longer it takes before the second one comes, so a big chance is usually better than an ordinary one. The xG of one kind of chance has

- Mean: $\mu_w = \dfrac{1}{X} \Big( 1 + \dfrac{2 (X - 2)}{w + 1} \Big)$
- Variance: $\sigma_w^2 = \dfrac{2 (w - 1)(X - 2)(X + w - 1)}{X^2 (w + 1)^2 (w + 2)}$

The skewness has no short formula and is computed from $P_w(r)$.

The large variance is the reason for drawing until the second white ball. It would be simpler to draw a fixed number of balls $K$ from the urn and let their red share be the xG, but the variance would then be at most $\mu_w (1 - \mu_w) / K$. Many balls give fine steps of xG but almost no spread, and few balls give a large spread but coarse steps. When the draw goes on until the second white ball, the length of the draw is itself a matter of luck. The steps can then be made as fine as we like by adding red balls, and the spread remains. With the example values, a big chance has an average xG of 0.41 and a standard deviation of 0.20. With $K = 20$ balls, which give equally fine steps, the standard deviation would be at most 0.11.

A shot is an ordinary chance with probability $1 - c$ and a big chance with probability $c$. The probability that its xG is $(r + 1) / X$ is therefore

$$
P(r) = (1 - c) \thinspace P_{w_o}(r) + c \thinspace P_{w_b}(r)
$$

Writing $\mu_o$, $\sigma_o^2$, $\mu_b$ and $\sigma_b^2$ for the mean and variance of the two kinds, the xG of a shot has

- Mean: $(1 - c) \mu_o + c \mu_b$
- Variance: $(1 - c) \sigma_o^2 + c \sigma_b^2 + c (1 - c)(\mu_b - \mu_o)^2$

The first two parts of the variance are the spread within each kind of chance, and the last is there because the two kinds have different averages. The skewness is again computed from the probabilities. The teams only enter through $c$. How good each kind of chance is depends on luck alone.

The table and the figure show this for a home shot at a level score when both teams have drawn four red balls into their match urns.

<!-- table 4.7 start -->
**The xG of a shot, with example values**

| Kind | Share of the shots | Mean | Standard deviation | Skewness |
| --- | --- | ---: | ---: | ---: |
| Ordinary chance | 90% | 0.100 | 0.059 | 1.43 |
| Big chance | 10% | 0.410 | 0.203 | 0.29 |
| Any shot | 100% | 0.130 | 0.125 | 2.92 |
<!-- table 4.7 end -->

![The xG of an ordinary chance, a big chance and any shot](figures/4-xg.png)

Most shots are ordinary chances with a low xG, and the big chances give the distribution its long tail to the right. This is why a shot has a much larger skewness than either kind of chance has alone. About half of the variance comes from the difference between the two averages, and the rest from the spread within each kind. A better team gets more big chances, so its tail is thicker.

The spread does not change how many goals to expect, since section 4.8 only needs the average xG. It matters when skill is inferred from real shots in chapter 5, because the model must then be able to produce every xG that occurs, and about as often as it does in real matches. Section 8.3 compares the two.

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
The formula lies inside the bars for 180 of the 189 values, 95%, as expected from chance alone.
<!-- table 4.9 end -->

The formulas therefore agree with the rules. The panels for the number of shots look worse than the rest only because their axes cover a very small range: the formula gives a mean of exactly 25 shots in every matchup, so luck is all the panel shows.

The check does not say whether the model looks like real football, since the parameters are only examples. Section 8.3 compares the fitted model with the Premier League.
