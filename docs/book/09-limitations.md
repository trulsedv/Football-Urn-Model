# 9. Known limitations

> **Done.** See the status table in [README.md](README.md).

This chapter gathers what the model leaves out or gets wrong. It is meant for readers who want to judge how far the model can be trusted, or to build on it.

## 9.1 The assumptions

The table lists the assumptions the model rests on, where they are made and what is known about their cost.

| Assumption | Section | What it costs |
| --- | --- | --- |
| A team has one skill for attack and defence | 2.2 | Not measured. A team that is good at only one of them is described wrongly. |
| Some opponents do not suit a team, but this counts as form | 2.2 | Not measured |
| Finishing is luck once the xG is given | 2.3 | Not measured. Teams with very good finishers or goalkeepers are rated too low. |
| Understat's xG is right | 2.5 | In all ten training seasons together it is about 5% higher than the goals from the shots, and more in 2024/25. |
| The parameters are the same in every season | 7.7 | The average xG of a shot rose by about a quarter over the ten training seasons, and the model does not follow. It gives too many goals in most of the first seasons and too few in the last (section 8.1). |
| Penalties are shots like all others | 5.1 | Not measured. A penalty counts as a small sign that the team is good. |
| The number of shots does not depend on the teams or the score | 3.3 | Small. Matches where the home team is stronger have about one shot more when the two teams are not both weak. |
| All matches have the same tempo urn | 3.3 | The number of shots varies too little (section 8.3). |
| Skill decides which kind of chance a shot is, but not how good chances of each kind are | 3.5 | Shots with an xG below 0.10 say almost nothing about skill, while in the Premier League the worst of them come from weaker teams (section 8.3). |
| Only who leads matters, not by how much or how late in the match | 3.4, 3.5 | Not measured |
| Skill changes by the same amount between any two matches, also over the summer | 5.7 | Not measured. Teams that have changed much over the summer are probably rated wrongly for a while. |
| The beliefs about the teams are independent | 5.6 | The inference is too sure of the level of the whole league, but not of the differences between teams (section 5.11). |
| All promoted teams start with the same belief | 7.6 | Not measured. The first matches of a very good or very weak promoted team are probably predicted poorly. |

## 9.2 What the fitted model gets wrong

Section 8.3 shows four differences between the fitted model and the Premier League. The number of shots varies too little, the home team's share of them varies too much, matches between weak teams get too good chances and matches between strong teams too poor ones, and the number of goals varies too much between weak teams. The model also has too many shots with an xG between 0.15 and 0.29. Appendix B.6 describes three more observations that do not fit, with ideas for what may cause them: the narrow starting beliefs, and two ranges of xG that say something else about skill in the Premier League than in the model.

The third of these has a deep cause. In the rules, the defending team's red balls cancel the attacking team's, so two weak teams create as good chances as two strong ones. In the Premier League, they do not. For the same reason, shots reveal how much better one team is than another, but hardly how good both of them are. Red balls can therefore not be compared between leagues, or over many years.

The tempo pool of section 8.3 would remove the first difference. The others would need changes to the rules of the match urns or the shot urns.

## 9.3 What the data can and cannot tell

The fitted numbers of balls are not the only ones that fit. Quite different numbers can give nearly the same matches (appendix B.3), so single parameters should not be read as facts. The predictions suffer less, since they depend on what the parameters do together. They do, however, treat the fitted parameters as if they were the true ones, which can make them a little too sure.

The data does not show red cards, although a team with ten players both shoots less and is more often behind. Some of what the model takes for form or for an effect of the score is probably due to them.

Everything is fitted to one league, the Premier League, and tested on one season. A season is enough to reveal a poor model, but not to tell two good ones apart. If the model is used for another league, it has to be fitted again.

The model has not been compared with the odds of bookmakers. They know about injuries, line-ups and transfers, which the model does not, so it should not be expected to beat them.
