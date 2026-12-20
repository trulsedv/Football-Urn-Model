# 5. Inference

> **Draft, ready for review.** See the status table in [README.md](README.md).

Chapter 4 goes from skill to matches: the urns are filled, and the match is played. This chapter goes the other way. Nobody can look into a real team's skill pool, but we can watch its matches, and they tell us something about how many red balls it holds.

The idea is to keep a *belief* about each team: a probability for every number of red balls its skill pool could hold. After a match, the numbers that fit the match well become more probable, and the others less. A single match says little, since it also depends on form and luck, but over many matches the belief gathers around the true skill.

Sections 5.1 to 5.5 work out how well a match fits given skill pools. Sections 5.6 to 5.8 use that to update the beliefs. Sections 5.9 to 5.11 test the inference on simulated teams, whose true skill is known.

## 5.1 What is observed

A match is observed as a list of shots. For each shot we know which team took it and its xG. The rest of the match says nothing more about skill in this model:

- The number of shots comes from the tempo urn, which is the same whoever plays (section 4.4).
- Whether a shot becomes a goal depends only on its xG (section 4.7). Once the xG is known, the goals and the result are luck.

The observed match is written $D = (t_1, v_1), \dots, (t_N, v_N)$, where $t_i$ is $H$ or $A$ for the team that took shot $i$, and $v_i$ is the shot's xG.

## 5.2 One shot

Suppose first that we know the match urns: the home team has drawn $j$ red balls and the away team $k$. With the home team's extra red balls, the match urns then hold $m_H = j + x_H$ and $m_A = k$ red balls. From these, chapter 4 gives the probability $q$ that the home team takes a shot, the probabilities $\beta_H$ and $\beta_A$ that the shot is a big chance for the home or the away team (section 4.5), and the probability of each xG (section 4.6).

A home shot is either an ordinary chance, with probability $q - \beta_H$, or a big chance, with probability $\beta_H$. Let $P_H^o(v \mid j, k)$ and $P_H^b(v \mid j, k)$ be the probabilities that the two kinds of chance have xG $v$. The probability that a shot is taken by the home team and has xG $v$ is then

$$
\ell_H(v \mid j, k) = (q - \beta_H) \thinspace P_H^o(v \mid j, k) + \beta_H \thinspace P_H^b(v \mid j, k)
$$

The away team takes the shot with probability $1 - q$, so in the same way

$$
\ell_A(v \mid j, k) = (1 - q - \beta_A) \thinspace P_A^o(v \mid j, k) + \beta_A \thinspace P_A^b(v \mid j, k)
$$

## 5.3 All the shots of a match

The balls are put back after every shot, so when the match urns are known, one shot does not affect the next. The probability of all the shots is therefore the probabilities of each shot multiplied together:

$$
L(D \mid j, k) = \prod_{i: t_i = H} \ell_H(v_i \mid j, k) \prod_{i: t_i = A} \ell_A(v_i \mid j, k)
$$

The first product runs over the home team's shots and the second over the away team's. The result is called the *likelihood* of the match. It takes in both who took the shots and how good they were.

## 5.4 From match urns to skill pools

In reality, we do not know the match urns either. What we want is the likelihood for given skill pools, with $m_{s,H}$ and $m_{s,A}$ red balls. It is the average over all the match urns the teams could have drawn, where each pair counts as much as it is probable. The probabilities $h$ come from section 4.3:

$$
L(D \mid m_{s,H}, m_{s,A}) = \sum_{j} \sum_{k} h(j \mid m_{s,H}, M_s, M_u) \thinspace h(k \mid m_{s,A}, M_s, M_u) \thinspace L(D \mid j, k)
$$

This is how the inference allows for form. The match urns are filled once and used for the whole match, so a team that plays well all day may be a good team, or an ordinary team on a good day.

Pairs of match urns that would tie for ever (section 4.5) are left out, by giving them a likelihood of 0.

## 5.5 Real xG and the model's xG

The urns can only give certain xG values, $u_1 \lt u_2 \lt \dots \lt u_V$. With the rough-fit parameters of appendix B.1 there are 862 of them, from 0.01 to 0.97. A real xG can be any number in between, so it usually falls between two of them.

Such a shot is shared between the two values, and the nearest one gets the larger part. If $v$ lies between $u_r$ and $u_{r+1}$, the lower value $u_r$ gets the weight

$$
w = \frac{u_{r+1} - v}{u_{r+1} - u_r}
$$

and the upper value $u_{r+1}$ gets the rest, $1 - w$. A home shot's factor in section 5.3 is then $w \thinspace \ell_H(u_r \mid j, k) + (1 - w) \thinspace \ell_H(u_{r+1} \mid j, k)$, and an away shot's is the same with $\ell_A$. A real xG below $u_1$ or above $u_V$ counts as $u_1$ or $u_V$.

This is an approximation. It should matter little as long as the values lie close together and cover the real ones.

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

There is one simplification here. After a match, the beliefs about the two teams are tied together: if one of them is better than we thought, the other probably is too, since they matched each other as they did. The inference drops that link and treats every team's belief as independent of the others, because following the links through a whole league would take far too many combinations. The tests in section 5.11 show no visible harm from this.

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

Nobody knows the true skill of a real team, so the inference is tested on simulated matches, where it is known. The inference sees only the shots. All the tests use the rough-fit parameters of appendix B.1, with 1500 balls in a skill pool and 182 drawn into a match urn.

The first test is of the calculation itself. For two pairs of match urns, the simulator took 200,000 shots each, and the share of each kind of shot was compared with the probability from section 5.2. A kind of shot is a team and an xG value, for example a home shot with a certain xG.

<!-- check 5.9 start -->
The simulated share lies within two standard errors of the calculated probability for 720 of 759 kinds of shot, 95%, as expected from chance alone.
<!-- check 5.9 end -->

In the second test, a weak team with 938 red balls and a strong team with 1029 play ten matches against each other. Their skill does not change, so $\sigma = 0$. Both teams start with the same belief, spread evenly from 914 to 1053 red balls. The figure shows the middle of each belief as the estimate, with as much probability above it as below. The 80% interval is the middle 80% of the belief.

![Estimated skill of a weak and a strong team over ten matches](figures/5-tiny-case.png)

The left side shows one series of ten matches. The estimates wander, because form and luck differ from match to match. At the end, the strong team's true skill lies just above its interval. That is not a fault, since an 80% interval should miss about one time in five.

The right side shows the average over 1,000 such series. Now the luck evens out, and the estimates move steadily towards the true skills. After ten matches a small gap is left, because the even first belief still pulls both estimates a little towards the middle.

## 5.10 Testing with a league

In the third test, twenty teams play two seasons. Every team's skill is constant through the first season and follows its own smooth curve through the second. The inference is not told this. It starts with the same even belief about every team, and assumes a drift of $\sigma = 0.002$ all the time, which is 3 red balls between matches.

![True skill, match urns and estimated skill of twenty teams through two seasons](figures/5-season.png)

Orange is the true skill and blue is the estimate, both read on the left axis. Green shows the red balls each team drew into its match urns, which is its form, read on the right axis. The inference does not see these draws. The axes are lined up, so when green is above orange, the team has drawn better than its skill would give. About one in seven of the dots falls outside the panels.

The estimates take large steps in the beginning, because the inference starts without knowing anything about the teams. After about ten matches they are steadier. In real use this happens only when a team is new to the model, for example after promotion. The other teams start a season from what is already known.

Blue does not follow orange exactly, and green shows the main reason. A team with 938 red balls in its skill pool draws about 114 into its match urn on average, and a team with 1029 draws about 125. That is a difference of 11 between a weak and a strong team, but the luck of the draw typically moves a single match urn by 6. Even the average of five matches is typically off by almost 3. A team can therefore look better or worse than it is for weeks, and the estimate is pulled along. Team 05 gets worse at the start of the second season, but draws well in most of its matches, so its estimate stays too high.

To see past the luck, the same teams play the same two seasons 100 times, with the same true skills but new draws every time. The next figure shows the averages.

![True skill, average match urn and average estimate of twenty teams through two seasons](figures/5-season-average.png)

The average match urn follows the true skill all the way, also when it changes. In a single league this is hard to see, because the changes are small compared with the luck: in the second season Team 12 goes from 951 to 995 red balls in its skill pool, which gives only about 5 more in the match urn.

In the first season, the average estimates find the true skill. After 38 matches they are typically less than one red ball away. The misses in the first season of the single league are therefore luck, and not something the inference gets wrong every time.

In the second season, the average estimates follow the changes with a delay. This is not luck. A few good matches can just as well be good form, so the inference has to see more of them before it moves far. Team 12 is the clearest example: at the end of the season, its average estimate is still about 20 red balls behind.

## 5.11 Does the inference know how uncertain it is?

An estimate is more useful when we also know how far off it can be. If the inference is right about its own uncertainty, the 80% interval should hold the true skill about 80% of the time.

To test this, 100 leagues played two seasons each, with new skills for the teams in every league. This was done in two ways. In one, the skills changed at random between matches, exactly as the inference assumes. In the other, they were constant in the first season and followed smooth curves in the second, as in section 5.10. The table shows how often the interval held the true skill.

<!-- table 5.11 start -->
**Share of true skills inside the 80% interval**

| How skill changes | Assumed $\sigma$ | 1 match | 10 matches | 38 matches | 48 matches | 76 matches |
| --- | ---: | --- | --- | --- | --- | --- |
| As the inference assumes | 0.002 | 80% | 80% | 82% | 82% | 82% |
| Constant, then curves | 0.001 | 91% | 83% | 87% | 78% | 59% |
| Constant, then curves | 0.002 | 91% | 84% | 92% | 87% | 79% |
| Constant, then curves | 0.003 | 91% | 87% | 93% | 90% | 86% |
<!-- table 5.11 end -->

When skill changes as the inference assumes, the share stays close to 80%. This is what we should see if the calculation is right, and if it does little harm to treat the teams as independent.

When skill is first constant and then changes, no single $\sigma$ suits both seasons. With 0.002, the interval is wider than it needs to be at the end of the first season, and about right at the end of the second. With 0.001, the inference becomes far too sure of itself when the skills change. With 0.003, it is less sure than it could be in both seasons.

The shares after one match are high in the last three rows because the first belief is wider than it needs to be: few of the simulated teams have a skill near the ends of its range.

With $\sigma = 0.002$, the 80% interval is still about 33 red balls wide after two seasons. That is about a third of the distance between the weak and the strong team of section 5.9. More matches would not make it much narrower, because the old ones say less and less when skill may be changing.
