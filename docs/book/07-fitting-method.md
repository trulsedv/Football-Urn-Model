# 7. Fitting method

> **Done.** See the status table in [README.md](README.md).

This chapter shows how the parameters of the model are found from real matches. The idea is simple: good parameters give good predictions. Every match is predicted before it is played, the predictions are compared with what happened, and the parameters that give the smallest error are chosen. The chapter defines the error, says which parameters are fitted, and describes the search. Appendix B.3 tests the method on simulated matches, where the right answer is known, and chapter 8 uses it on the Premier League.

## 7.1 Two levels

The fit works on two levels. The outer level chooses the parameters that all teams share: the ball counts of chapter 4, the drift $\sigma$ of section 5.7 and the starting beliefs of section 7.6. The inner level runs the inference of chapter 5 through all the matches with the parameters being tried, and gives the error.

The skills of the teams are not parameters of the fit. They come out of the inference, whatever parameters are tried.

## 7.2 What is predicted

Each match is predicted from the beliefs about the two teams just before it, so every prediction uses earlier matches only. Going through the matches in the order they were played, the inference widens the beliefs by the drift (section 5.7), predicts the match (chapter 6), and then updates the beliefs with what happened (section 5.6).

Three things are predicted: the number of shots in the match (section 4.4), how many of them the home team takes (section 6.2), and the xG of each shot, given the team that takes it and the game state (section 6.3). Goals and results are left out of the error. They hold much more luck than shots and xG, and they are needed later, to choose between fits and to test the final model (section 7.9).

The shots of a match share the same match urns, but each shot is still compared with the prediction on its own. The error only asks how well each of them was foreseen.

## 7.3 A common scale for xG

Predictions made with different parameters must be compared on the same scale. The urns can only give certain values of xG, and which ones depends on the parameters, while a real xG can be any number. Section 5.5 solved this by letting an xG between two of the urn's values count partly as each of them. Seen from the other side, each value $v$ of the urn is spread over a triangle, which is highest at $v$ and falls to zero at the urn's next value on either side.

The scale itself is the same for all parameters: it has an edge at every hundredth, $e_1 = 0.01, e_2 = 0.02, \dots, e_{99} = 0.99$. For each edge, the model gives the probability that the xG is at most $e_b$. It is the sum, over the values the urns can give, of the probability of the value (section 6.3) times the part of its triangle that lies below the edge.

The triangles also help the search. Without them, the error would jump each time a small change of a parameter moved one of the urn's values past an edge.

## 7.4 The ranked probability score

Each prediction is scored with the *ranked probability score*. It compares what was predicted with what happened at every edge of the scale. Let $F_b$ be the predicted probability that the value is at most $e_b$. Let $O_b$ be 1 if the observed value was at most $e_b$, and 0 if it was not. The score is

$$
\mathrm{RPS} = \sum_b \big(F_b - O_b\big)^2
$$

and lower is better. For the number of shots, the edges are the whole numbers 0, 1, 2 and so on.

The score has three properties that the fit needs. First, it rewards honest predictions. Suppose that the value is at most $e_b$ with the true probability $p$. The expected contribution from this edge is then

$$
p \thinspace (F_b - 1)^2 + (1 - p) \thinspace F_b^2 = (F_b - p)^2 + p \thinspace (1 - p)
$$

which is smallest when $F_b = p$. Second, a near miss costs less than a far miss, since it is wrong at fewer edges. Third, the score of a prediction has an upper limit, which the log of the probability has not. An observation that the model says is impossible would give an infinite log score, and a few shots that the urns can hardly give would then decide the parameters for all the others.

## 7.5 The error

The error of a match adds up the scores of the number of shots $N$, of the number of home shots $N_H$ when $N$ is known, and of the xG of the $N$ shots:

$$
E_{\text{match}} = \mathrm{RPS}(N) + \mathrm{RPS}(N_H \mid N) + \lambda \sum_{i=1}^{N} \mathrm{RPS}(v_i)
$$

The error of the fit, $E$, is the sum over all the matches in the training seasons.

It would seem simpler to score the home and the away shots separately, but that lets one weakness of the model harm another part of it. The number of shots in real matches varies more than the tempo urn can give (section 8.3). If the two teams' shots were scored separately, the fit could make up for this by letting the share of shots vary too much. When $N$ is known, only the share is left to explain.

The weight $\lambda$ sets how much the xG counts against the number of shots. The error cannot choose it, since the error itself depends on it. Such a setting is called a *hyperparameter*, and section 7.9 shows how it is chosen.

The error can be computed faster than shot by shot. All shots of the same team in the same match and game state have the same prediction. If there are $y$ of them, and a share $\bar{O}_b$ of them had an xG of at most $e_b$, the scores at this edge add up to

$$
\sum_{i=1}^{y} (F_b - O_{ib})^2 = y \thinspace (F_b - \bar{O}_b)^2 + y \thinspace \bar{O}_b \thinspace (1 - \bar{O}_b)
$$

The last term does not depend on the prediction, so it is the same for all parameters and is left out.

## 7.6 The starting beliefs

Before a team's first match, nothing is known about it except where it comes from. The twenty teams of the first season all start with the same belief, a normal distribution over the red balls in the skill pool with mean $\mu_1$ and standard deviation $\tau_1$. Teams that are promoted later are usually weaker, so they share another one, with mean $\mu_2$ and standard deviation $\tau_2$. A team that is relegated and comes back counts as a new team, since much may have happened in the meantime.

These four numbers are parameters like the others. All matches therefore count in the error, also the first ones of each team.

## 7.7 What is fitted and what is fixed

Fourteen parameters are fitted: nine ball counts of the rules in section 4.2, the red share of the tempo urn, the drift, and three of the four starting beliefs. The other five are fixed.

| Fixed | Value | Why |
| --- | --- | --- |
| $n$ | 900 | More rounds always fit slightly better (below) |
| $M_t$ | 9000 | Only the red share of this urn matters |
| $X$ | 100 | It lets the xG take the same values as in the data, in steps of 0.01 |
| $M_s$ | 1500 | It only sets how finely skill is divided (appendix B.5) |
| $\mu_1$ | 616 | Matches show how strong teams are compared with each other, not the level of the whole league (below) |

The number of rounds would grow without limit in a fit. With $p_t$ as the red share of the tempo urn, the number of shots has mean $n p_t$ and variance $n p_t (1 - p_t)$. For a given mean, the variance grows with $n$ and approaches the mean, so with 25 shots on average the standard deviation can never be above 5. In real matches it is about 5.8, so a fit would always ask for more rounds. With 900 rounds, the standard deviation is 1.4% below the limit, and there is almost nothing left to gain.

The level of the league is hidden because everything in a match compares two teams. If all teams get the same number of extra red balls, the shares of shots stay nearly the same, and the small change in xG can be made up for by changing the draws. Appendix B.3 shows that $\mu_1$ can be moved by 200 red balls in either direction while the error rises by less than 0.1%, and that is about ten times the distance between a weak and a strong team. It is therefore fixed at 616, and all other skills are measured from there.

Appendix B.5 lists these and all the other choices that were made by hand.

## 7.8 The search

The error is a sum of squares, and this makes the search efficient. Write it as $E = \sum_k r_k^2$, where each *gap* $r_k$ is the difference between prediction and observation at one edge, for one match, times $\sqrt{\lambda y}$ for the xG. If parameter $i$ is moved by $\delta_i$ steps, each gap changes by nearly the same amount for every step. Call this change $J_{ki}$. It is found by moving one parameter at a time a little and running through all the matches again. After a move of all the parameters, the error is about

$$
E(\delta) \approx \sum_k \Big( r_k + \sum_i J_{ki} \thinspace \delta_i \Big)^2
$$

The lowest point is where the derivative with respect to every $\delta_i$ is zero:

$$
\sum_j \Big( \sum_k J_{ki} \thinspace J_{kj} \Big) \delta_j = - \sum_k J_{ki} \thinspace r_k
$$

This is one linear equation for each parameter, and solving them gives the best move of all the parameters at the same time. The search makes this move, finds new $J_{ki}$ there, and goes on until no move lowers the error. This is known as the Gauss–Newton method.

Two things are added to make it work here. The first is caution. Far from the lowest point the approximation is poor, and a long move can make the error larger. The sum $\sum_k J_{ki}^2$ in equation $i$ is therefore multiplied by $1 + \kappa$, which makes the moves shorter. When a move fails, $\kappa$ is made ten times larger and the move is tried again. When it succeeds, $\kappa$ is made ten times smaller. The second is whole balls. The moves have to be whole numbers, but rounding all of them at once can give a poor point, since parameters often have to move together. They are therefore rounded one at a time, starting with the one where a single ball matters most. After each rounding, the equations are solved again for those that are left.

The search stops when a move lowers the error by less than 1. That is a small change: in the simulated seasons of appendix B.3, luck alone made the best fit about 12 or more better than the true parameters.

The search can end in a place that is only the lowest nearby. The reason is the small whole numbers, above all the draws $K_a$, $K_d$ and $K_T$ that choose between the two shot urns. If $K_T$ is 2 when 3 is best, the other two draws can make up for most of it, and to change all three at once is not a small move. The search is therefore run from many starting points, and the end point with the lowest error is kept.

## 7.9 Training, validation and test

The seasons are split in three, in the order they were played. The last season is the *test season*, the one before it is the *validation season*, and all the earlier ones are the *training seasons*. The parameters are fitted on the training seasons only. The inference then runs on through the other two with these parameters, so the beliefs about the teams are always up to date.

The validation season chooses $\lambda$ and judges changes to the model, because the training error cannot do so. This is the usual way to choose a hyperparameter, and it is done in rounds: something is changed, judged on the validation season and changed again.

A choice made on one season has two weaknesses. The first is that luck plays a part. A season has only 380 matches, so a value of $\lambda$ can win because it happened to suit those matches, and another season might have chosen a different one. The second is that the winner's score in the validation season is probably a little too good, since it was chosen for being high there. Every new round adds to this. The test season deals with the second weakness. No parameter and no choice in the present model was made with it, so its score favours no model, and it is used once, at the end. It does not show whether another $\lambda$ would have been better, and it must not be used to change the choice.

The test season is not completely unseen, however. The seasons were not split until late in the project, on 29 December 2026. Until then, 2025/26 was one of the seasons that the model was compared with. Those comparisons supported two ideas that are still in the rules: that skill decides which team gets the shots more than how many shots there are, and that better teams also get better chances. Both have since been checked again with the training seasons only (appendix B.2), and all the numbers have been chosen again without the test season.

One season cannot tell similar models apart. Among the values of $\lambda$ that it cannot tell from its best one, the choice is therefore the one that predicts the results of the training seasons best. These results are not part of the error, so the fit has not seen them.

Validation and test use the results of the matches. Each match is predicted as a home win, a draw or an away win (section 6.4), and the score is the log of the probability given to what happened. Here nothing is close to impossible, so the log is safe, and it also has the property that the best expected score goes to the true probabilities.

The urn model is compared with two others, which are fitted on the same training seasons:

- *Fixed rates* give every match the shares of home wins, draws and away wins in the training seasons. They know nothing about the teams.
- *Elo* gives each team a rating that rises when it does better than expected and falls when it does worse. It knows only the results.

With ratings $R_H$ and $R_A$ and a home advantage $a$, Elo here uses the strength $w = 10^{(R_H - R_A + a)/800}$ and gives a home win, a draw and an away win probabilities in proportion to $w$, $\nu$ and $1/w$. After the match, the home team's rating changes by $K_E$ times the difference between its result, counted as 1, ½ or 0, and what was expected. The away team's rating changes by the same amount in the other direction. The numbers $a$, $\nu$, $K_E$ and the first rating of promoted teams are chosen to give the best average log score in the training seasons.

Two models are compared match by match. The difference between their scores is

$$
\Delta = \log p_{\text{urn}} - \log p_{\text{other}}
$$

which is positive when the urn model gave the higher probability to what happened. The result is the mean of $\Delta$ over the $R = 380$ matches of the season. Its accuracy is

$$
d = z \thinspace \frac{s_\Delta}{\sqrt{R}}
$$

where $s_\Delta$ is the standard deviation of $\Delta$ over the matches. With $z = 1$, the mean lies within $d$ of its expected value with a probability of 68%. That is enough for an indication, which is all that one season can give. A mean above $d$ indicates that the urn model is better, and a mean below $-d$ that the other model is. In between, the season cannot tell them apart.

The values of $\lambda$ are compared in the same way, each with the best one. The score of a single model also has a standard error, which is the standard deviation of its log scores over the matches, divided by $\sqrt{R}$. It is much larger than $d$, but it is mostly luck that the models share: a surprising result lowers the score of all of them. This luck cancels in $\Delta$, so $d$ is the one that says whether two values of $\lambda$ can be told apart.

A larger validation set would make the choice of $\lambda$ safer. Both errors shrink with $\sqrt{R}$, so they would be about 30% smaller with two seasons and half as large with four. The price is that the extra seasons must be taken from the training. With two validation seasons, nine would be left to fit the parameters on instead of ten, and the standard errors of the parameters would be about 5% larger. One season is kept here, since the gain is not large enough to be clearly worth this.
