# 8. Fitting to real data

> **Done.** The last section compares the models on the validation season. The final test is made after the author's review. See the status table in [README.md](README.md).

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

The search was run with five values of the weight $\lambda$ from section 7.5. With $\lambda = 0.3$ it started from twenty random points, where each parameter was between 60% and 165% of its value in the rough fit (appendix B.3). With the other weights it started from the six best places where these searches ended.

<!-- table 8.2 weights start -->
**The best fit with each weight**

| λ | Score, validation season | Against the best, with accuracy d | Score, training seasons | Typical gap (section 8.3) | SD of the home share of shots |
| ---: | ---: | --- | ---: | ---: | ---: |
| 0.03 | -0.9854 | -0.0067 ± 0.0055 | -0.9713 | 2.4 | 0.151 |
| 0.1 | -0.9835 | -0.0048 ± 0.0055 | -0.9705 | 2.4 | 0.153 |
| 0.3 | -0.9816 | -0.0029 ± 0.0054 | -0.9698 | 2.3 | 0.160 |
| 1 | -0.9789 | -0.0001 ± 0.0043 | -0.9714 | 2.7 | 0.182 |
| 3 | -0.9787 |  | -0.9798 | 4.4 | 0.216 |

In the Premier League, the last column is 0.145.
<!-- table 8.2 weights end -->

The weight was chosen by the rule in section 7.9. The validation season gives the best score to $\lambda = 3$, but cannot tell it from 0.1, 0.3 and 1. Among these four, $\lambda = 0.3$ predicts the results of the training seasons best. The last two columns point the same way. A small weight makes too little use of the xG, while a large one makes the home team's share of the shots vary far more than it does in the Premier League.

The next table shows the fitted parameters. The best searches are those that ended within 5 of the lowest error, which is 53,986.

<!-- table 8.2 parameters start -->
**The fitted parameters**

| Parameter | Best fit | The 3 best searches | All 20 searches |
| --- | ---: | --- | --- |
| $m_t$ | 254 | 254 to 254 | 254 to 254 |
| $M_u$ | 1168 | 1166 to 1170 | 1065 to 1431 |
| $x_H$ | 10 | 10 to 10 | 4 to 10 |
| $K_s$ | 339 | 336 to 339 | 288 to 715 |
| $K_L$ | 6 | 6 to 6 | 0 to 7 |
| $m_c$ | 124 | 124 to 125 | 116 to 173 |
| $x_L$ | 80 | 79 to 80 | 74 to 94 |
| $K_a$ | 47 | 46 to 47 | 46 to 711 |
| $K_d$ | 41 | 40 to 41 | 40 to 683 |
| $X_o$ | 107 | 107 to 107 | 107 to 417 |
| $x_o$ | 2 | 2 to 2 | 2 to 6 |
| $X_b$ | 23 | 23 to 23 | 23 to 65 |
| $x_b$ | 7 | 7 to 7 | 7 to 14 |
| $\sigma$ | 0.00092 | 0.00092 to 0.00092 | 0.00033 to 0.00104 |
| $\tau_1$ | 11 | 11 to 11 | 3 to 12 |
| $\mu_2$ | 664 | 664 to 665 | 663 to 668 |
| $\tau_2$ | 7 | 7 to 7 | 2 to 7 |
<!-- table 8.2 parameters end -->

The best searches agree on nearly every ball. The other seventeen stopped between 19 and 944 above the lowest error, in valleys like those in appendix B.4. Eleven of them have the right number of red balls $x_o$ in the ordinary shot urn, and all but one of these end within 53. Four have one red ball more, and draws more than twice as large. They end about 33 above, since larger urns with larger draws give almost the same matches. The last two got stuck far away.

Some of the values can be read as facts about football:

- Home advantage is 10 extra red balls in a match urn of 1168. The home team's match urn also holds about 520 red balls from its skill pool, so this makes it nearly 2% redder.
- A lead makes a big chance more probable. The team in the lead gets one from 19% of its shots, and other teams from 12%.
- Skill changes by about 1.4 red balls from one match to the next, which adds up to about 8 over a season. That is a lot compared with the differences between the teams: the starting belief for the first season has a standard deviation of 11 red balls.
- Promoted teams start 6 red balls below the average of the first season's teams.

The rules of chapter 4 were not changed. A few parameters were fixed beforehand, for the reasons in section 7.7. All the values are in `src/football_urn_model/parameters/fitted.json`.

## 8.3 The fitted model against the Premier League

The fitted model is compared with the ten training seasons in the same way as the rough fit in appendix B.3. The matches are divided into nine groups by how strong the two teams were. There is one difference. In appendix B.3 the teams' skill was set from their final points, but here each match is predicted from what the model believed before it was played. To make the comparison fair, the rough fit is run in this way too, with the drift and the starting beliefs that were used in the simulated seasons of appendix B.4.

![The fitted model against the Premier League for nine groups of matches](figures/8-premier-league.png)

<!-- table 8.3 start -->
**Typical gap to the Premier League, in standard errors**

| Quantity | Statistic | Fitted model | Rough fit |
| --- | --- | ---: | ---: |
| Shots in a match, N | Mean | 1.8 | 1.8 |
| Shots in a match, N | Standard deviation | 3.9 | 3.9 |
| Shots in a match, N | Skewness | 1.6 | 1.6 |
| Home share of shots, S | Mean | 0.7 | 2.7 |
| Home share of shots, S | Standard deviation | 3.6 | 2.3 |
| Home share of shots, S | Skewness | 1.2 | 1.4 |
| xG of a home shot | Mean | 2.3 | 3.3 |
| xG of a home shot | Standard deviation | 1.2 | 1.4 |
| xG of a home shot | Skewness | 2.9 | 3.0 |
| xG of an away shot | Mean | 2.1 | 2.0 |
| xG of an away shot | Standard deviation | 1.5 | 1.5 |
| xG of an away shot | Skewness | 2.2 | 2.9 |
| Home goals | Mean | 3.5 | 4.4 |
| Home goals | Standard deviation | 3.9 | 4.1 |
| Home goals | Skewness | 1.9 | 1.8 |
| Away goals | Mean | 2.6 | 3.1 |
| Away goals | Standard deviation | 1.9 | 1.7 |
| Away goals | Skewness | 2.3 | 2.2 |
| Home share of shots, 27 cells | Mean | 2.8 | 2.6 |
| xG of a home shot, 27 cells | Mean | 1.3 | 1.9 |
| xG of an away shot, 27 cells | Mean | 1.5 | 1.4 |
| All |  | 2.3 | 2.5 |
<!-- table 8.3 end -->

The fitted model is slightly closer to the Premier League than the rough fit. The typical gap is the root mean square of the gaps, each measured in the standard errors of the real value. It is 2.3 against 2.5. A perfect model would have about 1, so the differences that remain are real and not chance.

The home team's share of the shots follows the strength of the teams almost exactly in all nine groups. The average xG and the average number of goals also rise and fall with the teams as they should, but not quite as much, and the average number of home goals has one of the largest gaps in the table. Part of that gap was expected: Understat's xG adds up to about 5% more than the goals, and the fit follows the xG.

There are four clear differences:

- The number of shots varies too little. Its standard deviation is 5.0 in the model and about 5.8 in the Premier League. Every match has the same tempo urn, so the model has no open or closed matches.
- The share of the shots varies too much. Its standard deviation is 0.16 on average, against 0.145. This is worse than in the rough fit. The xG asks for match urns that differ more from match to match than the shots do, and the fit is a compromise between the two.
- Matches between two weak teams get too good chances. In the model, the xG depends on the difference between the teams and hardly on how good both are. In the Premier League, shots are worse when both teams are weak and better when both are strong. Because of this, a home team that is the weaker of two weak teams scores 1.0 goals per match, and the model gives it 1.3.
- The number of goals varies too much. This follows partly from the last two.

The spread of xG over the shots is roughly right, but has a hole. The model never gives an xG between 0.20 and 0.29, which 1.7% of the real shots have. Ordinary chances stop below it and big chances start above it.

<!-- table 8.3 xg start -->
**Share of shots by xG**

| xG | Premier League | Fitted model |
| --- | --- | --- |
| 0.00 to 0.04 | 42.7% | 39.7% |
| 0.05 to 0.09 | 30.9% | 36.3% |
| 0.10 to 0.14 | 11.3% | 8.9% |
| 0.15 to 0.19 | 1.1% | 0.9% |
| 0.20 to 0.29 | 1.7% | 0.0% |
| 0.30 to 0.39 | 4.2% | 6.5% |
| 0.40 to 0.49 | 3.0% | 2.4% |
| 0.50 to 0.59 | 2.2% | 2.1% |
| 0.60 to 0.69 | 1.1% | 1.5% |
| 0.70 to 1.00 | 1.9% | 1.7% |
<!-- table 8.3 xg end -->

A tempo pool would remove the first difference. The tempo urn would then be drawn from a larger pool before each match, so that some matches got a redder one than others. This was tried (appendix B.7). The number of shots can then vary as much as in the Premier League, but the results of the matches are predicted no better. The number of shots says nothing about which team is stronger, so the pool cannot improve the beliefs about the teams either. It was therefore left out, to keep the rules simple.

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
| Validation | Elo | -0.9816 | -0.9877 | 0.0061 | 0.1926 | 0.0099 | Cannot tell |
| Validation | Fixed rates | -0.9816 | -1.0812 | 0.0996 | 0.3586 | 0.0184 | The urn model is better |
| Training | Elo | -0.9698 | -0.9740 | 0.0042 | 0.2079 | 0.0034 | The urn model is better |
| Training | Fixed rates | -0.9698 | -1.0632 | 0.0934 | 0.3495 | 0.0057 | The urn model is better |
<!-- table 8.4 end -->

The urn model is clearly better than the fixed rates. It is also ahead of Elo, but one season is not enough to be sure. The mean difference in the validation season is 0.006, and the accuracy is 0.010. That lead may also be slightly too large, since the same season was used to choose $\lambda$ and was looked at many times along the way.

The training seasons point the same way. The lead there is 0.004 with an accuracy of 0.003, which is just enough to indicate that the urn model is better. This is no independent test, but its faults pull in different directions. Elo has the advantage that it was fitted to these very results, while the urn model only saw the shots. The urn model has the advantage that $\lambda$ was chosen partly by these results.

The lead over Elo is about half of the 0.011 that appendix B.4 found in simulated matches, where the urn model was exactly right. The differences in section 8.3 may be one reason, since real matches do not follow the rules of the urns exactly.

## 8.5 Recommendation for the final test

One thing should be decided before the final test: whether to keep the rule for the gap in section 5.5, which reads a shot between the two kinds of chance as weak evidence of skill. Appendix B.7 shows that the results are predicted better without it. In the training seasons the gain is 0.0013 with an accuracy of 0.0008, and in the validation season 0.007 with an accuracy of 0.003. The gain has the same sign for every value of $\lambda$. The lead over Elo in the validation season would then be about 0.013 instead of 0.006.

The recommendation is to remove the rule and fit the parameters again, since the present ones were fitted with it. This also makes the inference simpler. It must be done before the test season is opened.

The rest of the design should be used as it is:

- the rules of chapter 4, without a tempo pool
- $\lambda$ chosen by the rule in section 7.9, which gave 0.3 here
- Elo and the fixed rates, fitted on the same ten training seasons

The parameters should not be fitted again with the validation season included. Ten seasons already decide them, so one more should change them little, and the test would then be of a model that nobody has looked at.

The test will probably not settle whether the urn model is better than Elo. If the true lead is about 0.005 and the accuracy is again about 0.010, the most probable conclusion is that one season cannot tell. The urn model should come out as clearly better than the fixed rates. If it does not, something is wrong.
