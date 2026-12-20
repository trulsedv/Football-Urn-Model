# 5. Inference

> **Draft, ready for review.** See the status table in [README.md](README.md).

Chapter 4 goes from skill to matches: it fills the urns and plays. This chapter goes the other way. A team's skill pool cannot be seen, but its matches can, and they tell something about how many red balls it holds.

The idea is to keep a belief about each team: a probability for every number of red balls the skill pool could hold. After a match, the numbers that make the match likely gain probability, and the others lose some. A single match says little, since it also depends on form and luck, but over many matches the belief gathers around the true skill.

Sections 5.1 to 5.5 work out how likely a match is for given skill pools. Sections 5.6 to 5.8 use that to update the beliefs, and section 5.9 tests whether the inference finds skills that are known.

## 5.1 What is observed

A match is observed as a list of shots. For each shot we know which team took it and its xG. The inference uses nothing else, because the rest says nothing more about skill:

- The number of shots comes from the tempo urn, which is the same whoever plays (section 4.4).
- Whether a shot becomes a goal depends only on its xG (section 4.7). Once the xG is known, the goals and the result are luck.

The observed match is written $D = (t_1, v_1), \dots, (t_N, v_N)$, where $t_i$ is $H$ or $A$ for the team that took shot $i$, and $v_i$ is the shot's xG.

## 5.2 One shot

Suppose for now that the match urns are known. The home team has drawn $j$ red balls into its match urn and the away team $k$. Chapter 4 then gives everything about a shot: the probability $q$ that the home team takes it, the probabilities $\beta_H$ and $\beta_A$ of a home and an away big chance (section 4.5), and the probability of each xG (section 4.6).

A home shot with xG $v$ is either an ordinary chance or a big chance. Let $P_H^o(v \mid j, k)$ and $P_H^b(v \mid j, k)$ be the probabilities that a home ordinary chance and a home big chance have xG $v$. Adding the two ways, the probability that a shot is the home team's and has xG $v$ is

$$
\ell_H(v \mid j, k) = (q - \beta_H) \thinspace P_H^o(v \mid j, k) + \beta_H \thinspace P_H^b(v \mid j, k)
$$

and the same for the away team is

$$
\ell_A(v \mid j, k) = (1 - q - \beta_A) \thinspace P_A^o(v \mid j, k) + \beta_A \thinspace P_A^b(v \mid j, k)
$$

## 5.3 All the shots of a match

The balls are put back after every shot, so with known match urns the shots do not affect each other. The probability of the whole list of shots is therefore the product of the probabilities of each:

$$
L(D \mid j, k) = \prod_{i: t_i = H} \ell_H(v_i \mid j, k) \prod_{i: t_i = A} \ell_A(v_i \mid j, k)
$$

This is called the likelihood of the match. It takes in both how the shots were shared between the teams and how good they were.

## 5.4 From match urns to skill pools

The match urns are not seen either. They were drawn from the skill pools, so the likelihood for given skill pools is an average over every pair of match urns, each weighted by the probability of drawing it. With $m_{s,H}$ and $m_{s,A}$ red balls in the two skill pools, and $h$ from section 4.3:

$$
L(D \mid m_{s,H}, m_{s,A}) = \sum_{j} \sum_{k} h(j \mid m_{s,H}, M_s, M_u) \thinspace h(k \mid m_{s,A}, M_s, M_u) \thinspace L(D \mid j, k)
$$

The match urns are filled once and used for the whole match, so the average is taken over whole matches and not shot by shot. This is how the inference allows for form: a team that plays well all day may be a good team, or an ordinary team on a good day.

Pairs of match urns that would tie for ever (section 4.5) are left out, by giving them a likelihood of 0.

## 5.5 Real xG and the model's xG

The urns can only give certain xG values, $u_1 \lt u_2 \lt \dots \lt u_V$. With the rough-fit parameters of appendix B.1 there are 862 of them, from 0.01 to 0.97. A real xG can be any number, so it usually falls between two of them.

Such a shot is split between its two neighbours, so that the nearest one counts most. If $v$ lies between $u_r$ and $u_{r+1}$, the shot counts as $u_r$ with weight

$$
w = \frac{u_{r+1} - v}{u_{r+1} - u_r}
$$

and as $u_{r+1}$ with weight $1 - w$. In the product of section 5.3, a home shot's factor is then $w \thinspace \ell_H(u_r \mid j, k) + (1 - w) \thinspace \ell_H(u_{r+1} \mid j, k)$, and an away shot's the same with $\ell_A$. The weights are chosen so that the average of the two values is the real xG. A real xG outside the range counts as the nearest end, $u_1$ or $u_V$.

This is an assumption of the inference, and it costs little as long as the values lie close together and cover the real ones.

## 5.6 Updating the beliefs after a match

Let $\pi_H(s)$ be the belief about the home team before the match: the probability that its skill pool holds $s$ red balls, for every $s$ from 0 to $M_s$. Let $\pi_A(s)$ be the same for the away team. By Bayes' rule, the probability of a pair of skill pools after the match is its probability before the match times the likelihood of the match, scaled so that all pairs add up to 1:

$$
P(s_H, s_A \mid D) = \frac{\pi_H(s_H) \thinspace \pi_A(s_A) \thinspace L(D \mid s_H, s_A)}{\sum_{s} \sum_{s'} \pi_H(s) \thinspace \pi_A(s') \thinspace L(D \mid s, s')}
$$

The new belief about each team adds up the pairs over the other team's skill:

$$
\pi_H'(s_H) = \sum_{s_A} P(s_H, s_A \mid D), \qquad
\pi_A'(s_A) = \sum_{s_H} P(s_H, s_A \mid D)
$$

In this way the opponent counts: the same shots say more about a team when they came against a side believed to be strong.

The inference assumes that the beliefs about two teams are independent before they meet. That is not quite true. After a match, the same shots can be explained by two strong teams or by two weak ones, which ties the two beliefs together, and that link is dropped. Keeping it for a whole league would take far too many combinations. Section 5.9 shows that dropping it does little harm.

## 5.7 Skill changes between matches

Teams get better and worse, so an old match says less about a team's skill today than a new one. Before each match, the belief about a team is therefore spread out a little:

$$
\pi(s) = \sum_{s'} G(s \mid s') \thinspace \pi'(s')
$$

Here $G(s \mid s')$ is the probability that a skill pool with $s'$ red balls has $s$ at the next match. The inference assumes that the change follows a normal distribution around no change, with standard deviation $\sigma M_s$ red balls:

$$
G(s \mid s') = \frac{e^{-(s - s')^2 / 2 (\sigma M_s)^2}}{\sum_{r=0}^{M_s} e^{-(r - s')^2 / 2 (\sigma M_s)^2}}
$$

The drift $\sigma$ is a share of the skill pool, and it is the same between every pair of matches, whether they are three days or three weeks apart. It belongs to the inference and not to the game: the rules of chapter 4 do not say how skill changes. If $\sigma$ is too small, the inference trusts old matches too much and becomes too sure of itself. If it is too large, it forgets too fast and stays more uncertain than it has to. Its value is found in chapter 8, together with the parameters of the game.

## 5.8 Before the first match

Before a team's first match there is nothing to learn from, so the first belief has to be chosen. It can be spread evenly over a range of skill, or carried over from an earlier season. The choice matters less with every match the team plays.

## 5.9 Does the inference find the true skill?

With real teams nobody knows the true skill, so the inference is tested on simulated matches, where it is known. All tests use the rough-fit parameters of appendix B.1, with 1500 balls in each skill pool. The inference sees only the shots.

The first test is of the calculation itself. The probabilities of section 5.2 were compared with 400,000 simulated shots.

<!-- check 5.9 start -->
The simulated share lies within two standard errors of the calculated probability for 720 of 759 kinds of shot, 95%, as expected from chance alone.
<!-- check 5.9 end -->

In the second test, a weak team with 938 red balls and a strong one with 1029 play ten matches against each other. Their skill does not change, and $\sigma = 0$. Both start with the same belief, spread evenly from 914 to 1053 red balls. In the figure, the estimate is the middle of the belief, with as much probability above it as below, and the 80% interval holds the middle 80% of the belief.

![Estimated skill of a weak and a strong team over ten matches](figures/5-tiny-case.png)

In a single series, to the left, the estimates wander, because form and luck differ from match to match. After ten matches the strong team's true skill lies just above its interval, which should happen about one time in five. The averages over 1,000 series, to the right, move straight towards the true skills. They do not get all the way there, because ten matches are not enough to rule out that the teams are closer to each other.

The third test is a league of twenty teams that plays two seasons. Every team's skill is constant through the first season, and follows its own smooth curve through the second. The inference is not told any of this. It starts with the same even belief about every team, and assumes the same drift all the time, $\sigma = 0.002$, which is 3 red balls between matches.

The figure also shows, in green, the red balls each team drew into its match urns, which is its form (section 4.3). They belong to the axis on the right, since a match urn holds only 182 balls. The two axes are lined up, so that the same share of red balls is at the same height. When the green is above the true skill, the team has drawn better than its skill would give. The luckiest and unluckiest draws, about one in seven, fall outside the panels. The inference does not see these draws either.

![True skill, form and estimated skill of twenty teams through two seasons](figures/5-season.png)

The large steps in the beginning come from starting with no knowledge: when every skill is about equally likely, a single match moves the estimate a lot. After ten matches or so the estimates are steadier. In real use this happens only when a team is new to the model, for example after promotion. The other teams start a season from what is already known.

The estimates do not follow the true skill exactly, and the green dots and lines show the main reason. The weakest team the parameters allow draws about 114 red balls into its match urn on average, and the strongest about 125. That is a difference of 11, but in a single match a team typically draws about 6 more or fewer than its skill would give. Even the average of five matches is typically off by almost 3. A team can therefore look better or worse than it is for weeks, and the estimate is pulled along. Team 5 gets worse at the start of the second season, but draws well for many matches, so its estimate stays too high. The inference cannot tell a good team from an ordinary team in good form until it has seen many matches. Luck with the shots adds to this.

To see past the luck, the same twenty teams play the same two seasons 100 times, with the same true skills but new draws every time. The next figure shows the average of the estimates and of the match urns, with the same axes.

![True skill, average match urn and average estimate of twenty teams through two seasons](figures/5-season-average.png)

The average match urn follows the true skill all the way, also when it changes. The changes are small compared with the luck of a single match: in the second season, Team 12 goes from 951 to 995 red balls in its skill pool, which gives only about 5 more in the match urn. That is why they are hard to see in the single league.

On average, the estimates also find the true skill in the first season, and at the end of it they are less than one red ball away for a typical team. The misses in the single league are therefore bad luck, and not something the inference always gets wrong.

When the skills start to change, the average follows with a delay. This is not luck, but the price of being careful: a few good or bad matches can just as well be form, so the inference waits for more of them before it moves far. Team 12 improves a lot in the second season, and at the end the average estimate is still about 20 red balls behind.

The inference should also know how uncertain it is. The table counts how often the true skill lies inside the 80% interval when the two seasons are played 100 times. If the inference is right about its own uncertainty, that should be about 80%. Here the teams' skills are also new each time.

<!-- table 5.9 start -->
**Share of true skills inside the 80% interval**

| How skill changes | Assumed $\sigma$ | 1 match | 10 | 38 | 48 | 76 matches |
| --- | ---: | --- | --- | --- | --- | --- |
| As the inference assumes | 0.002 | 80% | 80% | 82% | 82% | 82% |
| Constant, then curves | 0.001 | 91% | 83% | 87% | 78% | 59% |
| Constant, then curves | 0.002 | 91% | 84% | 92% | 87% | 79% |
| Constant, then curves | 0.003 | 91% | 87% | 93% | 90% | 86% |
<!-- table 5.9 end -->

When skill changes exactly as the inference assumes, the share is close to 80% all the way. The method is therefore right, and treating the teams' beliefs as independent does no visible harm.

When skill is first constant and then changes, no single $\sigma$ is right all the time. With 0.002 the inference is less sure than it could be in the first season, when nothing changes, and about right at the end of the second. With 0.001 it becomes far too sure of itself when the skills change. With 0.003 it is less sure than it could be in both seasons. The shares after one match are above 80% because few of the simulated teams lie near the ends of the range that the first belief covers.

Even after two seasons, the 80% interval is about 33 red balls wide, which is about a third of the distance between the weakest and the strongest team. Form and luck change so much from match to match that the skill cannot be pinned down more closely, as long as it may also be changing.
