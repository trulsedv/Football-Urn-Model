# 5. Inference

> **Done.** See the status table in [README.md](README.md).

Chapter 4 goes from skill to matches: the urns are filled, and the match is played. This chapter goes the other way. Nobody can look into a real team's skill pool, but we can watch its matches, and they tell us something about how many red balls it holds.

The idea is to keep a *belief* about each team: a probability for every number of red balls its skill pool could hold. After a match, the numbers that fit the match well become more probable, and the others less. A single match says little, since it also depends on form and luck, but over many matches the belief gathers around the true skill.

Sections 5.1 to 5.5 work out how well a match fits given skill pools. Sections 5.6 to 5.8 use that to update the beliefs. Sections 5.9 to 5.11 test the inference on simulated teams, whose true skill is known.

## 5.1 What is observed

A match is observed as a list of shots. For each shot we know which team took it, its xG and the game state, that is, whether the home team led, the score was level or the away team led when the shot was taken. The rest of the match says nothing more about skill in this model:

- The number of shots comes from the tempo urn, which is the same whoever plays (section 4.4).
- Whether a shot becomes a goal depends only on its xG (section 4.8). Once the xG is known, the goals and the result are luck. A goal still matters for the shots that follow, but only through the game state, which we know.

The observed match is written $D = (g_1, t_1, v_1), \dots, (g_N, t_N, v_N)$, where $g_i$ is the game state at shot $i$, $t_i$ is $H$ or $A$ for the team that took it, and $v_i$ is its xG. Real matches also have own goals. They are not shots and are left out of the list, but they count in the score. Penalties are shots like all others, although the rules of the game have no penalties. Their xG is always 0.76, so the inference reads a penalty as a very good chance, and as a small sign that the team is good.

## 5.2 One shot

Suppose first that we know the match urns: the home team has drawn $j$ red balls and the away team $k$. With the home team's extra red balls, the match urns then hold $m_H = j + x_H$ and $m_A = k$ red balls. From these, chapter 4 gives the probability $q_g$ that the home team takes a shot in game state $g$ (section 4.5) and the probability that it gets a big chance (section 4.6).

Write $c_H$ for the probability that a home shot is a big chance, and $c_A$ for an away shot. Both depend on the match urns and on who leads. Let $P^o(v)$ and $P^b(v)$ be the probabilities that an ordinary and a big chance have xG $v$ (section 4.7). They are the same for all teams. In game state $g$, the probability that a shot is taken by the home team and has xG $v$ is then

$$
\ell_H(v \mid g, j, k) = q_g \thinspace \big( (1 - c_H) \thinspace P^o(v) + c_H \thinspace P^b(v) \big)
$$

The away team takes the shot with probability $1 - q_g$, so in the same way

$$
\ell_A(v \mid g, j, k) = (1 - q_g) \thinspace \big( (1 - c_A) \thinspace P^o(v) + c_A \thinspace P^b(v) \big)
$$

## 5.3 All the shots of a match

The balls are put back after every shot, so when the match urns and the game state are known, one shot does not affect the next. The probability of all the shots is therefore the probabilities of each shot multiplied together:

$$
L(D \mid j, k) = \prod_{i: t_i = H} \ell_H(v_i \mid g_i, j, k) \prod_{i: t_i = A} \ell_A(v_i \mid g_i, j, k)
$$

The first product runs over the home team's shots and the second over the away team's. The result is called the *likelihood* of the match. It takes in both who took the shots and how good they were, and it does not blame a leading team for shooting less.

## 5.4 From match urns to skill pools

In reality, we do not know the match urns either. What we want is the likelihood for given skill pools, with $m_{s,H}$ and $m_{s,A}$ red balls. It is the average over all the match urns the teams could have drawn, where each pair counts as much as it is probable. The probabilities $h$ come from section 4.3:

$$
L(D \mid m_{s,H}, m_{s,A}) = \sum_{j} \sum_{k} h(j \mid m_{s,H}, M_s, M_u) \thinspace h(k \mid m_{s,A}, M_s, M_u) \thinspace L(D \mid j, k)
$$

This is how the inference allows for form. The match urns are filled once and used for the whole match, so a team that plays well all day may be a good team, or an ordinary team on a good day.

Pairs of match urns that would tie for ever (section 4.5) are left out, by giving them a likelihood of 0.

## 5.5 Real xG and the model's xG

The urns can only give xG in even steps of $1 / X$, while a real xG can be any number from 0 to 1. A real xG therefore has to be read as the values of the model that it lies close to. If the real xG $v$ lies between two neighbouring values $u$ and $u + 1/X$, it is shared between them, and the nearest one gets the larger part. The lower value gets the weight $w = 1 - X(v - u)$, which is 1 if $v = u$ and falls to 0 at the next value. The probability of $v$ then becomes

$$
P(v) = X \thinspace \big( w \thinspace P(u) + (1 - w) \thinspace P(u + 1/X) \big)
$$

The factor $X$ makes it a probability per unit of xG. It is the same for all shots and changes nothing in the beliefs. Below the lowest value and above the highest, a real xG counts as the lowest or the highest.

What does the xG of a shot say about the teams? The two kinds of chance have the same values, so the only question is how probable it is that the shot was a big chance. A team that gets a big chance with probability $c$ has a shot with xG $v$ with probability $(1 - c) P^o(v) + c P^b(v)$. Compare a strong team, with $c_1$, and a weak one, with a smaller $c_2$. The xG is more probable from the strong team by the factor

$$
\frac{(1 - c_1) + c_1 \rho(v)}{(1 - c_2) + c_2 \rho(v)}, \qquad \rho(v) = \frac{P^b(v)}{P^o(v)}
$$

This factor rises whenever $\rho$ rises, because $c_1 > c_2$. By section 4.7, $\rho$ is a constant times

$$
\binom{X - 4 - r + w_b}{w_b - 2} \Big/ \binom{X - 4 - r + w_o}{w_o - 2}
$$

When $r$ grows by one, the upper number is multiplied by $(X - 2 - r) / (X - 4 - r + w_b)$ and the lower by $(X - 2 - r) / (X - 4 - r + w_o)$. The big-chance urn has fewer white balls, $w_b < w_o$, so the upper number falls the least, and $\rho$ rises for every step. A higher xG therefore always says more for the shooting team than a lower one. No other property of the parameters is needed.

The figure shows this for a good and a bad match urn, one standard deviation above and below the average. Where the curve is above 1, the shot speaks for the good match urn. Almost all of the rise comes between 0.10 and 0.25. There, a shot goes from being almost surely an ordinary chance to being almost surely a big one. Below and above that range the curve still rises, but too little to see, because the two urns are the only thing the teams affect.

![How much the xG of a shot says about the shooting team's match urn](figures/5-xg-evidence.png)

## 5.6 Updating the beliefs after a match

Before the match, $\pi_H(s)$ is the belief about the home team: the probability that its skill pool holds $s$ red balls, for every $s$ from 0 to $M_s$. The belief about the away team is $\pi_A(s)$. Bayes' rule says that the probability of a pair of skill pools after the match is the probability before it times the likelihood of the match:

$$
P(s_H, s_A \mid D) \propto \pi_H(s_H) \thinspace \pi_A(s_A) \thinspace L(D \mid s_H, s_A)
$$

The sign $\propto$ means that the numbers are scaled afterwards, so that all the pairs add up to 1. As a simple example, suppose a team could only have 950 or 1000 red balls, and that both are equally probable. If the match is twice as likely with 1000 as with 950, the probabilities after the match are 2/3 and 1/3.

The new belief about one team adds up the pairs over every skill the other team could have:

$$
\pi_H'(s_H) = \sum_{s_A} P(s_H, s_A \mid D), \qquad
\pi_A'(s_A) = \sum_{s_H} P(s_H, s_A \mid D)
$$

In this way the strength of the opponent counts. The same good match raises the belief about a team more when it was played against a side believed to be strong.

There is one simplification here. After a match, the beliefs about the two teams are tied together: if one of them is better than we thought, the other probably is too, since they matched each other as they did. The inference drops that link and treats every team's belief as independent of the others, because following the links through a whole league would take far too many combinations. Section 5.11 shows what this costs.

## 5.7 Skill changes between matches

Teams get better and worse, so an old match says less about a team's skill today than a new one. Between two matches, the belief about a team is therefore spread out a little:

$$
\pi(s) = \sum_{s'} G(s \mid s') \thinspace \pi'(s')
$$

Here $\pi'$ is the belief after the last match, $\pi$ is the belief before the next one, and $G(s \mid s')$ is the probability that a skill pool with $s'$ red balls has changed to $s$. The inference assumes that small changes are more probable than large ones, following the bell shape of a normal distribution with standard deviation $\sigma M_s$ red balls:

$$
G(s \mid s') \propto \exp\left(-\frac{(s - s')^2}{2 (\sigma M_s)^2}\right)
$$

For each $s'$, the numbers are scaled so that they add up to 1 over every $s$.

The *drift* $\sigma$ is the typical change between two matches, as a share of the skill pool. It is the same whether the matches are three days or three weeks apart. If $\sigma$ is too small, the inference trusts old matches too much and becomes too sure of itself. If it is too large, it forgets too fast and is less sure than it could be. The drift belongs to the inference and not to the game, since the rules of chapter 4 do not say how skill changes. Its value is fitted in chapter 8, together with the parameters of the game.

## 5.8 Before the first match

Before a team's first match there is nothing to learn from, so the first belief has to be chosen. It can be spread evenly over a range of skills, or be carried over from an earlier season. The choice matters less with every match the team plays.

## 5.9 Testing with two teams

Nobody knows the true skill of a real team, so the inference is tested on simulated matches, where it is known. The inference sees only the shots and the game state. All the tests use the rough-fit parameters of appendix B.3, with 1500 balls in a skill pool and 1227 drawn into a match urn.

The first test is of the calculation itself. For two pairs of match urns and each of the three game states, the simulator took 200,000 shots, and the share of each kind of shot was compared with the probability from section 5.2. A kind of shot is a team, an ordinary or a big chance, and an xG value.

<!-- check 5.9 start -->
The simulated share lies within two standard errors of the calculated probability for 1186 of 1246 kinds of shot, 95%.
<!-- check 5.9 end -->

In the second test, a weak team with 598 red balls and a strong team with 634 play ten matches against each other. Their skill does not change, so $\sigma = 0$. Both teams start with the same belief, spread evenly from 589 to 643 red balls. The figure shows the middle of each belief as the estimate, with as much probability above it as below. The 80% interval is the middle 80% of the belief.

![Estimated skill of a weak and a strong team over ten matches](figures/5-tiny-case.png)

The left side shows one series of ten matches. The estimates wander, because form and luck differ from match to match, but they soon stay close to the true skills.

The right side shows the average over 1,000 such series. Now the luck evens out, and the estimates move steadily to the true skills. They end about 2 red balls too far apart. This small error comes from treating the two teams as independent (section 5.6).

## 5.10 Testing with a league

In the third test, twenty teams play two seasons. Every team's skill is constant through the first season and follows its own smooth curve through the second. The inference is not told this. It starts with the same even belief about every team, and assumes a drift of $\sigma = 0.001$ all the time, which is 1.5 red balls between matches.

![True skill, match urns and estimated skill of twenty teams through two seasons](figures/5-season.png)

Orange is the true skill and blue is the estimate, both read on the left axis. Green shows the red balls each team drew into its match urns, which is its form, read on the right axis. The inference does not see these draws. The axes are lined up, so when green is above orange, the team has drawn better than its skill would give. A few of the dots fall outside the panels.

The estimates take large steps in the beginning, because the inference starts without knowing anything about the teams. After about ten matches they are steadier. In real use this happens only when a team is new to the model, for example after promotion. The other teams start a season from what is already known.

Blue does not follow orange exactly, and green shows the main reason. A team with 598 red balls in its skill pool draws about 489 into its match urn on average, and a team with 634 draws about 519. That is a difference of 30 between a weak and a strong team, but the luck of the draw typically moves a single match urn by more than 7. Even the average of five matches is typically off by more than 3. A team can therefore look better or worse than it is for weeks, and the estimate is pulled along. Team 13 gets worse in the second season, but has a run of good draws halfway through it, so its estimate rises while its skill falls.

To see past the luck, the same teams play the same two seasons 100 times, with the same true skills but new draws every time. The next figure shows the averages.

![True skill, average match urn and average estimate of twenty teams through two seasons](figures/5-season-average.png)

The average match urn follows the true skill all the way, also when it changes.

In the first season, the average estimates find the differences between the teams, but almost every blue line lies about 1 red ball below the orange one. The reason is that the shots of a match show which team is better, and by how much, but hardly how good both of them are. The estimates therefore tell the teams apart, while the average of the whole league stays close to where the first belief put it. That was at 616 red balls, and the true average is between 617 and 618.

In the second season, the average estimates follow the changes with a delay. This is not luck. A few good matches can just as well be good form, so the inference has to see more of them before it moves far. Teams 12, 15 and 17 are the clearest examples: at the end of the season, their average estimates are still 5 to 6 red balls behind.

## 5.11 Does the inference know how uncertain it is?

An estimate is more useful when we also know how far off it can be. If the inference is right about its own uncertainty, the 80% interval should hold the true skill about 80% of the time.

To test this, 100 leagues played two seasons each, with new skills for the teams in every league. This was done in two ways. In one, the skills changed at random between matches, exactly as the inference assumes. In the other, they were constant in the first season and followed smooth curves in the second, as in section 5.10.

The table shows how often the interval held the true skill. The upper half looks at skill against the league average. There, the average error of the twenty estimates is taken away from each of them before they are compared with the truth. The lower half looks at the number of red balls itself.

<!-- table 5.11 start -->
**Share of true skills inside the 80% interval**

| Skill measured as | How skill changes | Assumed $\sigma$ | 1 match | 10 matches | 38 matches | 48 matches | 76 matches |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| Against the league average | As the inference assumes | 0.001 | 83% | 81% | 82% | 83% | 82% |
| Against the league average | Constant, then curves | 0.0005 | 94% | 85% | 90% | 81% | 65% |
| Against the league average | Constant, then curves | 0.001 | 94% | 87% | 93% | 89% | 86% |
| Against the league average | Constant, then curves | 0.0015 | 94% | 90% | 94% | 92% | 91% |
| Number of red balls | As the inference assumes | 0.001 | 83% | 77% | 75% | 74% | 74% |
| Number of red balls | Constant, then curves | 0.0005 | 94% | 84% | 83% | 78% | 66% |
| Number of red balls | Constant, then curves | 0.001 | 94% | 86% | 89% | 86% | 82% |
| Number of red balls | Constant, then curves | 0.0015 | 94% | 88% | 92% | 90% | 89% |
<!-- table 5.11 end -->

Against the league average, the share stays between 81% and 83% when skill changes as the inference assumes. This is what we should see if the calculation is right.

For the number of red balls, the share falls to about 74%, which is too low. The average of a whole league is typically 3 red balls off, as section 5.10 explained, and the inference does not know this. It treats the teams as independent, and twenty independent errors would mostly even out. The harm is small, because what a match will look like depends on the difference between the teams. Estimates that are all a little too low predict almost the same matches as the true skills do.

When skill is first constant and then changes, no single $\sigma$ suits both seasons. With 0.001, the interval is wider than it needs to be at the end of the first season, and only a little wide at the end of the second. With 0.0005, the inference becomes far too sure of itself when the skills change. With 0.0015, it is less sure than it could be in both seasons.

The shares after one match are high when skill follows the curves, because the first belief is then wider than it needs to be: few of these teams have a skill near the ends of its range.

With $\sigma = 0.001$, the 80% interval is still about 13 red balls wide after two seasons. That is about a third of the distance between the weak and the strong team of section 5.9. More matches would not make it much narrower, because the old ones say less and less when skill may be changing.

These tests use the rough fit and a drift that was chosen before the real one was known. The fit in chapter 8 gives a drift of 0.00036, about a third of 0.001. Appendix B.6 therefore repeats the test with the fitted parameters.
