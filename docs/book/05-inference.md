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

Suppose first that we know the match urns: the home team has drawn $j$ red balls and the away team $k$. With the home team's extra red balls, the match urns then hold $m_H = j + x_H$ and $m_A = k$ red balls. From these, chapter 4 gives the probability $q_g$ that the home team takes a shot in game state $g$ (section 4.5) and the probability of each xG (section 4.7).

A home shot is an ordinary chance with probability $1 - c$ and a big chance with probability $c$, where $c$ depends on whether the home team leads (section 4.6). Let $P_H^o(v \mid j, k)$ and $P_H^b(v \mid j, k)$ be the probabilities that the two kinds of chance have xG $v$. In game state $g$, the probability that a shot is taken by the home team and has xG $v$ is then

$$
\ell_H(v \mid g, j, k) = q_g \thinspace \big( (1 - c) \thinspace P_H^o(v \mid j, k) + c \thinspace P_H^b(v \mid j, k) \big)
$$

The away team takes the shot with probability $1 - q_g$, so in the same way, with the $c$ of the away team,

$$
\ell_A(v \mid g, j, k) = (1 - q_g) \thinspace \big( (1 - c) \thinspace P_A^o(v \mid j, k) + c \thinspace P_A^b(v \mid j, k) \big)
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

The urns can only give certain xG values, while a real xG can be any number from 0 to 1. A real xG therefore has to be read as the values of the model that it lies close to. This is done separately for each kind of chance.

Take one kind of chance, whose shot urn holds $X$ balls. Its values lie at even steps of $1 / X$. If the real xG $v$ lies between two neighbouring values $u$ and $u + 1/X$, it is shared between them, and the nearest one gets the larger part. The lower value gets the weight $w = 1 - X(v - u)$, which is 1 if $v = u$ and falls to 0 at the next value. The probability of $v$ then becomes

$$
P(v) = X \thinspace \big( w \thinspace P(u) + (1 - w) \thinspace P(u + 1/X) \big)
$$

The factor $X$ is there because the two kinds of chance have steps of different length. Each value stands for the real xG around it, and the shorter the steps, the narrower the range it covers. The same probability on a narrower range means that the real xG lies closer together there. Below the lowest value and above the highest, a real xG counts as the lowest or the highest.

One case needs a rule of its own, because the urns leave a gap. An ordinary chance almost never gets an xG above 0.20, and a big chance never gets one below $u_b = x_b / X_b$, which is about 0.3 or 0.4. About one real shot in fifty falls between the two.

Take a shot with an xG of 0.25. The model can only explain it as an ordinary chance where the shooting team drew far more red balls than the defending team. That almost never happens, and when it does, the shooting team's match urn is probably very good. The shot would therefore count as strong evidence of skill, much stronger than most other shots. The reason may instead be that the urns have no value there.

The figure shows how much a shot's xG says about the shooting team. It compares a good match urn with a bad one, one standard deviation above and below the average. Along the orange line, every shot is read as an ordinary chance. An xG of 0.10 is then 1.3 times as probable from the good match urn as from the bad one, and an xG of 0.25 is 2.9 times as probable.

![How much the xG of a shot says about the shooting team's match urn](figures/5-xg-evidence.png)

The rule gives the model a second explanation: the shot may be a big chance that was a little worse than the urns can show. The lowest value of a big chance then also stands for the real xG below it. Real shots there are rare, so this explanation must be made much less probable than a big chance at $u_b$ itself. It gets a hundredth of the weight:

$$
P^b(v) = \frac{1}{100} \thinspace X_b \thinspace P^b(u_b), \qquad v \lt u_b
$$

The two explanations are added together, and the more probable one decides what the shot says. At an xG of 0.10, ordinary chances are so common that the hundredth makes no difference. In the middle of the gap, an ordinary chance is even rarer than the hundredth. The shot is then read as a big chance without a surplus, which says little about the team, as the blue line shows.

The number 1/100 was chosen by hand and is not fitted. Appendix B.7 tries other values on real matches. They show that the rule goes too far: the results are predicted slightly better with a smaller weight, and best without the rule. A shot in the gap thus seems to say something about the team after all. The rule is still used everywhere in this book, and section 8.5 says what should be done about it.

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

Nobody knows the true skill of a real team, so the inference is tested on simulated matches, where it is known. The inference sees only the shots and the game state. All the tests use the rough-fit parameters of appendix B.3, with 1500 balls in a skill pool and 781 drawn into a match urn.

The first test is of the calculation itself. For two pairs of match urns and each of the three game states, the simulator took 200,000 shots, and the share of each kind of shot was compared with the probability from section 5.2. A kind of shot is a team, an ordinary or a big chance, and an xG value.

<!-- check 5.9 start -->
The simulated share lies within two standard errors of the calculated probability for 335 of 342 kinds of shot, 98%.
<!-- check 5.9 end -->

In the second test, a weak team with 633 red balls and a strong team with 707 play ten matches against each other. Their skill does not change, so $\sigma = 0$. Both teams start with the same belief, spread evenly from 614 to 726 red balls. The figure shows the middle of each belief as the estimate, with as much probability above it as below. The 80% interval is the middle 80% of the belief.

![Estimated skill of a weak and a strong team over ten matches](figures/5-tiny-case.png)

The left side shows one series of ten matches. The estimates wander, because form and luck differ from match to match, but they soon stay close to the true skills.

The right side shows the average over 1,000 such series. Now the luck evens out, and the estimates move steadily to the true skills. They end about 2 red balls too far apart. This small error comes from treating the two teams as independent (section 5.6).

## 5.10 Testing with a league

In the third test, twenty teams play two seasons. Every team's skill is constant through the first season and follows its own smooth curve through the second. The inference is not told this. It starts with the same even belief about every team, and assumes a drift of $\sigma = 0.002$ all the time, which is 3 red balls between matches.

![True skill, match urns and estimated skill of twenty teams through two seasons](figures/5-season.png)

Orange is the true skill and blue is the estimate, both read on the left axis. Green shows the red balls each team drew into its match urns, which is its form, read on the right axis. The inference does not see these draws. The axes are lined up, so when green is above orange, the team has drawn better than its skill would give. A few of the dots fall outside the panels.

The estimates take large steps in the beginning, because the inference starts without knowing anything about the teams. After about ten matches they are steadier. In real use this happens only when a team is new to the model, for example after promotion. The other teams start a season from what is already known.

Blue does not follow orange exactly, and green shows the main reason. A team with 633 red balls in its skill pool draws about 330 into its match urn on average, and a team with 707 draws about 368. That is a difference of 38 between a weak and a strong team, but the luck of the draw typically moves a single match urn by almost 10. Even the average of five matches is typically off by more than 4. A team can therefore look better or worse than it is for weeks, and the estimate is pulled along. Team 17 gets better at the start of the second season, but then has a run of bad draws, so its estimate falls while its skill rises.

To see past the luck, the same teams play the same two seasons 100 times, with the same true skills but new draws every time. The next figure shows the averages.

![True skill, average match urn and average estimate of twenty teams through two seasons](figures/5-season-average.png)

The average match urn follows the true skill all the way, also when it changes.

In the first season, the average estimates find the differences between the teams, but almost every blue line lies about 3 red balls below the orange one. The reason is that the shots of a match show which team is better, and by how much, but hardly how good both of them are. The estimates therefore tell the teams apart, while the average of the whole league stays close to where the first belief put it. That was at 670 red balls, and the true average is 673.

In the second season, the average estimates follow the changes with a delay. This is not luck. A few good matches can just as well be good form, so the inference has to see more of them before it moves far. Teams 02 and 12 are the clearest examples: at the end of the season, their average estimates are still 13 and 10 red balls behind.

## 5.11 Does the inference know how uncertain it is?

An estimate is more useful when we also know how far off it can be. If the inference is right about its own uncertainty, the 80% interval should hold the true skill about 80% of the time.

To test this, 100 leagues played two seasons each, with new skills for the teams in every league. This was done in two ways. In one, the skills changed at random between matches, exactly as the inference assumes. In the other, they were constant in the first season and followed smooth curves in the second, as in section 5.10.

The table shows how often the interval held the true skill. The upper half looks at skill against the league average. There, the average error of the twenty estimates is taken away from each of them before they are compared with the truth. The lower half looks at the number of red balls itself.

<!-- table 5.11 start -->
**Share of true skills inside the 80% interval**

| Skill measured as | How skill changes | Assumed $\sigma$ | 1 match | 10 matches | 38 matches | 48 matches | 76 matches |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| Against the league average | As the inference assumes | 0.002 | 84% | 81% | 82% | 83% | 84% |
| Against the league average | Constant, then curves | 0.001 | 94% | 84% | 91% | 80% | 66% |
| Against the league average | Constant, then curves | 0.002 | 94% | 86% | 94% | 89% | 86% |
| Against the league average | Constant, then curves | 0.003 | 94% | 89% | 94% | 92% | 90% |
| Number of red balls | As the inference assumes | 0.002 | 82% | 76% | 72% | 71% | 72% |
| Number of red balls | Constant, then curves | 0.001 | 94% | 81% | 83% | 73% | 65% |
| Number of red balls | Constant, then curves | 0.002 | 94% | 83% | 89% | 84% | 83% |
| Number of red balls | Constant, then curves | 0.003 | 94% | 86% | 91% | 89% | 87% |
<!-- table 5.11 end -->

Against the league average, the share stays between 81% and 84% when skill changes as the inference assumes. This is what we should see if the calculation is right.

For the number of red balls, the share falls to about 72%, which is too low. The average of a whole league is typically 6 red balls off, as section 5.10 explained, and the inference does not know this. It treats the teams as independent, and twenty independent errors would mostly even out. The harm is small, because what a match will look like depends on the difference between the teams. Estimates that are all a little too low predict almost the same matches as the true skills do.

When skill is first constant and then changes, no single $\sigma$ suits both seasons. With 0.002, the interval is wider than it needs to be at the end of the first season, and only a little wide at the end of the second. With 0.001, the inference becomes far too sure of itself when the skills change. With 0.003, it is less sure than it could be in both seasons.

The shares after one match are high when skill follows the curves, because the first belief is then wider than it needs to be: few of these teams have a skill near the ends of its range.

With $\sigma = 0.002$, the 80% interval is still about 25 red balls wide after two seasons. That is about a third of the distance between the weak and the strong team of section 5.9. More matches would not make it much narrower, because the old ones say less and less when skill may be changing.

These tests use the rough fit and a drift that was chosen before the real one was known. The fit in chapter 8 gives a drift of 0.0009, less than half of 0.002. Appendix B.6 therefore repeats the test with the fitted parameters, and the inference passes it there too.
