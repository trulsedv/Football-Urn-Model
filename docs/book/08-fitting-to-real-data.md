# 8. Fitting to real data

This chapter fits the model to the Premier League with the method of chapter 7. It first describes the data, then the fit, then how well the fitted model matches real matches, and last how well it predicts results.

## 8.1 The data

The data is every shot in the Premier League, with the xG that Understat gave it. The ten seasons from 2014/15 to 2023/24 are the training seasons, 2024/25 is the validation season and 2025/26 is the test season.

Understat itself is down, so the shots come from copies made by others. The training seasons come from the archive [worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data), and the last two from [xGTables](https://www.xgtables.io/understat-data/). The file for 2025/26 has only been checked for missing shots. It stays closed until the test, when it gets the checks below.

The copies are good. Three things were checked, and the table shows the results:

- The copies agree. Both have the seasons from 2017/18 and the first half of 2024/25. Every shot and own goal in those matches has the same minute, team, outcome and xG in both.
- No goals are missing. In every match, the goals among the shots, own goals included, add up to the final score.
- The xG means nearly the same in every season. A penalty always has an xG of 0.761. All the shots are also compared with the average xG of shots with the same distance, angle, body part and situation in all the seasons. A value of 1.05 means that a season's shots were given 5% more xG than the same kinds of shot usually get.

<!-- table 8.1 start -->
**The seasons, and the checks of their data**

| Season | Shots | Equal in both copies | Goals add up | xG of a penalty | Average xG | xG against the same shots in all seasons | xG per goal |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| 2014/15 | 9881 |  | 380 of 380 | 0.761 | 0.099 | 0.97 | 1.04 |
| 2015/16 | 9781 |  | 380 of 380 | 0.761 | 0.101 | 0.98 | 1.00 |
| 2016/17 | 9725 |  | 380 of 380 | 0.761 | 0.102 | 0.96 | 0.97 |
| 2017/18 | 9257 | 9287 of 9287 | 380 of 380 | 0.761 | 0.109 | 0.99 | 1.02 |
| 2018/19 | 9629 | 9661 of 9661 | 380 of 380 | 0.761 | 0.115 | 1.02 | 1.06 |
| 2019/20 | 9394 | 9427 of 9427 | 380 of 380 | 0.761 | 0.117 | 0.99 | 1.10 |
| 2020/21 | 9197 | 9235 of 9235 | 380 of 380 | 0.761 | 0.115 | 1.00 | 1.07 |
| 2021/22 | 9741 | 9775 of 9775 | 380 of 380 | 0.761 | 0.113 | 1.00 | 1.06 |
| 2022/23 | 9598 | 9644 of 9644 | 380 of 380 | 0.761 | 0.119 | 1.01 | 1.10 |
| 2023/24 | 10474 | 10524 of 10524 | 380 of 380 | 0.761 | 0.125 | 1.01 | 1.09 |
| 2024/25 | 9844 | 5211 of 5211 | 380 of 380 | 0.761 | 0.126 | 1.05 | 1.14 |
<!-- table 8.1 end -->

The average xG of a shot has risen a lot, from 0.099 in the first season to 0.125 in the last training season. Only a small part of this is Understat's doing. The same kind of shot got about 3% less than average in the first seasons and 5% more in the validation season, with a standard error of about 1%. The rest is a change in football: teams take better shots than they did ten years ago.

The model does not know this. It has the same parameters in every season, so its average xG is too high in the first seasons and too low in the last. This should matter little for which team looks stronger, since both teams in a match get the same increase. The number of goals suffers more, and with it the probability of a draw, which falls when there are more goals. Nothing is done about it here, and chapter 9 lists it among the limitations. A correction for each season would not be known until the season was over.

No shot has an xG of 0.00. The lowest is 0.005, so no special rule is needed for such shots.

## 8.2 The fit

The search was run with five values of the weight $\lambda$ from section 7.5. With $\lambda = 0.3$ it started from twenty random points, where each parameter was between 60% and 165% of its value in an early, rough fit (appendix B.5). They ended between 54,198 and 54,333, less than 0.3% apart. With the other weights it started from the six best places where these searches ended.

<!-- table 8.2 weights start -->
**The best fit with each weight**

| λ | Score, validation season, with standard error | Against the best, with accuracy d | Score, training seasons | Typical gap (section 8.3) | SD of the home share of shots |
| ---: | --- | --- | ---: | ---: | ---: |
| 0.03 | -0.9851 ± 0.0226 | -0.0065 ± 0.0042 | -0.9717 | 2.4 | 0.150 |
| 0.1 | -0.9853 ± 0.0225 | -0.0067 ± 0.0043 | -0.9719 | 2.4 | 0.153 |
| 0.3 | -0.9839 ± 0.0226 | -0.0053 ± 0.0036 | -0.9710 | 2.3 | 0.153 |
| 1 | -0.9835 ± 0.0220 | -0.0049 ± 0.0037 | -0.9713 | 2.3 | 0.154 |
| 3 | -0.9786 ± 0.0223 |  | -0.9733 | 2.1 | 0.163 |

In the Premier League, the last column is 0.145.
<!-- table 8.2 weights end -->

The weight was chosen by the rule in section 7.9. The validation season gives the best score to $\lambda = 3$, and the other four are behind by more than the accuracy, so the rule chooses 3. Each score has a standard error of about 0.022, which is far more than the differences between them, but most of it is luck that the five fits share. What counts is the accuracy of the differences, about 0.004.

The choice is not a safe one. The other four are behind by only 1.3 to 1.6 times the accuracy. With two validation seasons, the accuracy would be about 0.003, and the same differences would be about twice as large as it. The differences could also turn out smaller, since the best of five values has probably had some luck. The results of the training seasons are predicted best with 0.3, and the lead of 3 in the validation season is small. It also depends on details of the fit. In a test where the match urn was allowed to be larger, the search ended with 1458 balls and nearly the same error, but its score in the validation season was -0.9813 instead of -0.9786. The rule was still followed, since a rule that is changed after seeing the results is no rule.

The next table shows the fitted parameters. The best searches are those that ended within 5 of the lowest error, which is 366,242.

<!-- table 8.2 parameters start -->
**The fitted parameters**

| Parameter | Best fit | The 3 best searches | All 6 searches |
| --- | ---: | --- | --- |
| $m_t$ | 254 | 254 to 254 | 254 to 254 |
| $M_u$ | 1449 | 1449 to 1450 | 1441 to 1450 |
| $x_H$ | 4 | 4 to 4 | 4 to 4 |
| $K_s$ | 1057 | 1057 to 1079 | 1057 to 1080 |
| $K_L$ | 12 | 12 to 13 | 12 to 13 |
| $K_a$ | 23 | 23 to 23 | 23 to 30 |
| $K_d$ | 31 | 31 to 31 | 31 to 39 |
| $K_T$ | 3 | 3 to 3 | 3 to 3 |
| $w_o$ | 47 | 47 to 47 | 47 to 47 |
| $w_b$ | 4 | 4 to 4 | 4 to 4 |
| $\sigma$ | 0.00036 | 0.00035 to 0.00036 | 0.00034 to 0.00036 |
| $\tau_1$ | 2 | 2 to 2 | 2 to 2 |
| $\mu_2$ | 603 | 603 to 603 | 603 to 605 |
| $\tau_2$ | 2 | 2 to 2 | 2 to 2 |
<!-- table 8.2 parameters end -->

The six searches agree on nearly every ball. The last three ended about 23 above the lowest error, with larger draws $K_a$ and $K_d$.

Some of the values can be read as facts about football:

- Home advantage is 4 extra red balls in a match urn of 1449. The match urn also holds about 595 red balls from the skill pool, so this is 0.7% more red balls. It is enough to give the home team 56% of the shots between equal teams when the score is level.
- A lead makes a big chance more probable. Between equal teams, the one in the lead gets a big chance from 23% of its shots, and otherwise a team gets one from 14 or 15%.
- Skill changes by about half a red ball from one match to the next, which adds up to about 3 over a season. The teams are not far apart either: nine in ten of the estimates lie between 604 and 622 red balls.
- Promoted teams start 13 red balls below the average of the first season's teams.

Two of the values are hard to believe. The starting beliefs have standard deviations of only 2 red balls, both for the first season and for promoted teams. The model is therefore too sure of these teams in their first matches. The smaller weights give wider beliefs, but it has not been found out why the large weight makes them so narrow. Appendix B.6 describes this and some possible causes.

A few parameters were fixed beforehand, for the reasons in section 7.7. All the values are in `src/football_urn_model/parameters/fitted.json`.

### How good the teams have been

With these parameters, the inference follows all 35 teams that played in the training and validation seasons. The figure shows the estimate of each team before each of its matches, and has a gap where the team was not in the league. The grey field is the validation season. Nobody knows the true skill of a real team, so unlike the figure in section 5.10, this one cannot show whether the estimates are right.

![The estimated skill of every Premier League team from 2014/15 to 2024/25](figures/8-team-skill.png)

The estimates agree with what is known about the teams. The highest of all is 628 red balls, reached by Manchester City in 2017/18 and again in 2018/19, two seasons when they won the league. The lowest is 600, and one of the teams that reached it is Southampton in 2024/25, who finished last. Leicester won the league in 2015/16, but their estimate was never above 618 that season, and five teams were on average more than two red balls better. If the model is right, luck had much to do with their title.

The figure also shows the narrow starting beliefs. All the teams of the first season start at 616, and it takes many matches before the best and the worst are told apart.

Red balls in different seasons should not be compared directly. The average of the league falls from 616 to 610 over the eleven seasons, and nearly all of it happens between the seasons. A relegated team leaves with an estimate of 607 on average, and the promoted team that takes its place starts at 603. The matches say who is better, but hardly how good the whole league is (appendix B.3), so nothing brings the average back up. It may be that the league has become weaker, but the model cannot know. What counts is therefore how far a team is above or below the grey line. Predictions are hardly affected, since they depend on the difference between the two teams.

Appendix B.8 takes a closer look at the team that changed the most within a season.

## 8.3 The fitted model against the Premier League

The fitted model is compared with the ten training seasons. The matches are divided into nine groups by how strong the two teams were, as in appendix B.2, and into the 27 cells by game state. Each match is predicted from what the model believed before it was played.

![The fitted model against the Premier League for nine groups of matches](figures/8-premier-league.png)

<!-- table 8.3 start -->
**Typical gap between the fitted model and the Premier League, in standard errors**

| Quantity | Statistic | Typical gap |
| --- | --- | ---: |
| Shots in a match, N | Mean | 1.8 |
| Shots in a match, N | Standard deviation | 3.9 |
| Shots in a match, N | Skewness | 1.6 |
| Home share of shots, S | Mean | 1.1 |
| Home share of shots, S | Standard deviation | 4.2 |
| Home share of shots, S | Skewness | 1.2 |
| xG of a home shot | Mean | 2.6 |
| xG of a home shot | Standard deviation | 1.5 |
| xG of a home shot | Skewness | 2.5 |
| xG of an away shot | Mean | 2.3 |
| xG of an away shot | Standard deviation | 1.4 |
| xG of an away shot | Skewness | 1.9 |
| Home goals | Mean | 3.4 |
| Home goals | Standard deviation | 2.6 |
| Home goals | Skewness | 1.6 |
| Away goals | Mean | 2.6 |
| Away goals | Standard deviation | 1.2 |
| Away goals | Skewness | 2.0 |
| Home share of shots, 27 cells | Mean | 1.6 |
| xG of a home shot, 27 cells | Mean | 1.6 |
| xG of an away shot, 27 cells | Mean | 1.7 |
| All |  | 2.1 |
<!-- table 8.3 end -->

The typical gap is the root mean square of the gaps, each measured in the standard errors of the real value. It is 2.1 in all. A perfect model would have about 1, so the differences are real and not chance.

The home team's share of the shots follows the strength of the teams closely in all nine groups. The average xG and the average number of goals also rise and fall with the teams as they should, but not as much. The largest gap of all is in the matches where the home team is the stronger of two strong teams: it scores 2.5 goals on average, and the model gives it 2.1.

There are four clear differences:

- The number of shots varies too little. Its standard deviation is 5.0 in the model and about 5.8 in the Premier League. Every match has the same tempo urn, so the model has no open or closed matches.
- The share of the shots varies too much. Its standard deviation is 0.16 on average, against 0.145.
- Matches between two weak teams get too good chances, and matches between two strong teams too poor ones. In the model, the xG depends on the difference between the teams and hardly on how good both are. In the Premier League, shots are worse when both teams are weak and better when both are strong. Because of this, a home team that is the weaker of two weak teams scores 1.0 goals per match, and the model gives it 1.3.
- The number of goals varies too much in matches between weak teams, which follows partly from the last two.

The first difference, that the number of shots varies too little, could be removed with a *tempo pool*. The tempo urn would then be drawn from a larger pool before each match, so that some matches got a redder one than others. This was tried (appendix B.5). The number of shots can then vary as much as in the Premier League, but the results of the matches are predicted no better. The number of shots says nothing about which team is stronger, so the pool cannot improve the beliefs about the teams either. It was therefore left out, to keep the rules simple.

The spread of xG over the shots is roughly right, and every value from 0.01 to 0.99 can occur. The model is smoother than the real spread. It gives 5.5% of the shots an xG between 0.15 and 0.29, where the Premier League has 2.8%, and too few on both sides of that range.

<!-- table 8.3 xg start -->
**Share of shots by xG**

| xG | Premier League | Fitted model |
| --- | --- | --- |
| 0.00 to 0.04 | 42.7% | 43.5% |
| 0.05 to 0.09 | 30.9% | 31.3% |
| 0.10 to 0.14 | 11.3% | 8.3% |
| 0.15 to 0.19 | 1.1% | 2.5% |
| 0.20 to 0.29 | 1.7% | 3.0% |
| 0.30 to 0.39 | 4.2% | 3.0% |
| 0.40 to 0.49 | 3.0% | 2.8% |
| 0.50 to 0.59 | 2.2% | 2.3% |
| 0.60 to 0.69 | 1.1% | 1.7% |
| 0.70 to 1.00 | 1.9% | 1.5% |
<!-- table 8.3 xg end -->

Appendix B.7 shows the same comparison as histograms, for each group of matches and game state.

A higher xG should also be a sign of a better team, and in the model it always is (section 5.5). The next figure checks this against the real shots. A team's strength is its average points in the other matches of the season. For every range of xG, the figure shows how much stronger the shooting team is than its opponent, compared with other shots at the same venue and in the same game state. The model is measured in the same way, in a hundred seasons it has played itself. The small dip in its line near 0.55 is chance, since the xG should make almost no difference above 0.25 in the model (section 5.5).

![How much stronger the shooting team is than its opponent, by the xG of the shot](figures/8-xg-evidence.png)

Real shots with a high xG do come from stronger teams, and by about as much as in the model. There are two differences. The strength rises already at the lowest xG in the Premier League, and the model hardly sees any difference between shots below 0.10. Between 0.25 and 0.30, the real shots come from weaker teams than those on both sides. This dip rests on 1302 shots and lies more than three standard errors below zero. It was found by looking at many ranges, however, so it may be partly chance. If it is real, it may come from the kind of shots that get such an xG, but this has not been examined. The model cannot follow the dip, and is not meant to: a rule where a better chance spoke for a weaker team would make no sense as football. Appendix B.6 says more about both differences.

## 8.4 Predicting results

The model is now tested on what it was made for: saying how probable a home win, a draw and an away win are before a match is played. It is compared with Elo and the fixed rates, as described in section 7.9. The season is the validation season, 2024/25. The test season will replace it when the design is settled.

The first question is whether the probabilities can be trusted. Every match has three outcomes, so each model gave 1140 probabilities. They are put into bins of 10 percentage points. The figure compares the average probability in each bin with the share of those outcomes that happened. The number next to each dot says how many outcomes the bin holds.

![Predicted probabilities against how often the outcome happened in 2024/25](figures/8-calibration.png)

The urn model's probabilities agree with what happened. All its dots are within two standard errors of the line. One season cannot show more than that, since the bins with high probabilities hold few outcomes. The same is true of Elo, but outcomes that it gave between 50% and 80% happened somewhat less often than it said. The fixed rates are also close to the line, but they give every match the same three probabilities and so say nothing about which team is better.

The second question is which model gives the highest probability to what happens. The table shows the mean difference in log score, where a positive number means that the urn model is better.

<!-- table 8.4 start -->
**The urn model against Elo and fixed rates**

| Seasons | Other model | Score, urn | Score, other | Mean of Δ | $s_\Delta$ | Accuracy d | Conclusion |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Validation | Elo | -0.9786 | -0.9877 | 0.0091 | 0.2151 | 0.0110 | Cannot tell |
| Validation | Fixed rates | -0.9786 | -1.0812 | 0.1026 | 0.3734 | 0.0192 | The urn model is better |
| Training | Elo | -0.9733 | -0.9740 | 0.0006 | 0.2205 | 0.0036 | Cannot tell |
| Training | Fixed rates | -0.9733 | -1.0632 | 0.0898 | 0.3931 | 0.0064 | The urn model is better |
<!-- table 8.4 end -->

The urn model is clearly better than the fixed rates. It is also ahead of Elo, but one season is not enough to be sure. The mean difference in the validation season is 0.009, and the accuracy is 0.011. That lead is probably too large, since the same season was used to choose $\lambda$ and was looked at many times along the way.

The training seasons do not show the same lead. There the two models are equally good, with a mean difference of 0.001 and an accuracy of 0.004. This is no independent test, and Elo has the advantage that it was fitted to these very results, while the urn model only saw the shots.

In the simulated matches of appendix B.3, where the urn model was exactly right, it was 0.017 better than Elo. The lead on real matches is smaller. The differences in section 8.3 may be one reason, since real matches do not follow the rules of the urns exactly.

## 8.5 Recommendation for the final test

The recommendation is to use the design as it is in the final test:

- the rules of chapter 4, with two urns that shot urns are drawn from, and without a tempo pool
- $\lambda$ chosen by the rule in section 7.9, which gave 3 here
- Elo and the fixed rates, fitted on the same ten training seasons

The parameters should not be fitted again with the validation season included. Ten seasons already decide them, so one more should change them little, and the test would then be of a model that nobody has looked at.

The test will probably not settle whether the urn model is better than Elo. If the true lead is about 0.005 and the accuracy is again about 0.011, the most probable conclusion is that one season cannot tell. The urn model should come out as clearly better than the fixed rates. If it does not, something is wrong.
