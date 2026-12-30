# 2. A theory of football

> **Done.** See the status table in [README.md](README.md).

This chapter says how football is assumed to work, before anything is turned into urns. It is about where the differences between teams come from, and where luck comes in.

## 2.1 Skill, form and luck

Three things decide a match: how good the teams are, how good they are on the day, and luck in the match itself. All three vary, but at different speeds.

*Skill* is how good a team is over time. It changes slowly, as players come and go, get injured, improve or grow old. Some of the reasons are known and others are not, but nobody can measure the sum of them. From the outside, skill seems to drift a little from one match to the next.

*Form* is how good the team is on the day. A key player may sleep badly, another may be ill, and sometimes everything works. A good team can therefore be bad for a day without being a bad team. The next match starts afresh.

*Luck* is what remains when both teams are as good as they are that day. A shot hits the post and goes in, or hits the post and goes out. Football has few goals, so luck means more here than in most sports.

One match is therefore a noisy measurement of skill. If a team loses 3–0, it may be weak, it may have had a bad day, or it may have been unlucky. Many matches are needed to tell which, and by then the skill may have changed. This is the main difficulty that the rest of the book deals with.

## 2.2 Skill is one number

A team is assumed to have one skill, used both when it attacks and when it defends. Real teams can be better at one than at the other. But a team that keeps the ball both creates more and gives away less, so the two go together, and one number is easier to estimate than two.

It follows that a match between two teams depends only on their two skills and on who plays at home. Sometimes that is wrong. A team may do badly against one particular opponent because their styles do not suit each other. This belongs to the pair and not to either of the teams, and it would take many matches between the same two teams to measure it. Here it counts as form, which is a simplification.

## 2.3 What skill does in a match

A match is seen as a series of shots. For each shot, three questions matter: who takes it, how good the chance is, and whether it goes in. The Premier League shows what skill has to do with each of them (appendix B.2 and section 8.3).

Skill decides above all who shoots. When the home team is clearly stronger, it takes about two thirds of the shots, and when it is clearly weaker, a little under half. The number of shots in the match is almost the same whoever plays, about 25. A better team thus does not make a match with more shots. It takes shots from the other team.

Skill also makes the chances better, but less so. An *expected goals* value, or *xG*, says how probable it is that a shot becomes a goal, judged by things like the distance and the angle. The average is about 0.11. Better teams have a somewhat higher average, and so do teams that meet weak opponents.

Skill is assumed to have nothing to do with whether the shot goes in, once its xG is given. There are better and worse finishers, but over a season, most of the difference between a team's goals and its xG is assumed to be luck.

## 2.4 Home advantage and the score

Two other things change a match in a systematic way. The first is home advantage. Between equal teams, the home team takes about 55% of the shots.

The second is the score. A team in the lead can defend and wait, and the other team has to attack. The leading team therefore takes a smaller share of the shots, but gets better chances when the other team leaves space behind it. Appendix B.2 shows both in ten seasons of the Premier League. The number of shots hardly changes with the score.

## 2.5 Why look at shots and not goals

A match has about nine times as many shots as goals. Each shot says something about who had the upper hand, and its xG says how much, while a goal is a shot that also had luck. The shots should therefore reveal a team's skill in fewer matches than goals or results do.

This is an idea behind the model, and it is not tested directly in this book. Chapter 8 gives one indication: the model never uses results to judge the teams, and still predicts them about as well as Elo, which uses nothing else.

There is a price. xG is not something that can be observed. It comes from another model, made by those who deliver the data, and its errors come along. Section 8.1 checks the xG that is used here.
