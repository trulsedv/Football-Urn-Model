# 3. From theory to model

> **Done.** See the status table in [README.md](README.md).

This chapter turns the theory of chapter 2 into a game with urns, and gives the reasons for each choice. The exact rules follow in chapter 4.

## 3.1 Two demands

The model has to meet two demands. The first is that it can be played by hand. Everything random is a draw of balls from an urn, and there are no formulas that a player would need a computer for. This keeps the model honest: it can only contain what can be explained as a rule in a game. The number of balls may be impractical, as long as the game is possible in principle.

The second is that every probability can be calculated exactly. Skill cannot be seen, so it has to be found by asking how probable the observed shots are for each possible skill. If that could only be answered by simulating matches, it would take far too long. Draws from urns have simple, exact probabilities.

## 3.2 Skill, form and luck as urns

The three layers of section 2.1 become three kinds of draws.

| In football | In the model |
| --- | --- |
| Skill, which drifts slowly | The red balls in the team's skill pool, where a few balls are swapped between matches |
| Form on the day | The red balls the team happens to draw from its skill pool into its match urn |
| Luck in the match | All the draws during the match |

A match urn is a sample of the skill pool. A good team usually gets a good match urn, but not always. The number of balls in the match urn decides how much form means: a small sample varies more than a large one.

Home advantage is some extra red balls in the home team's match urn. They then help the team both when it attacks and when it defends, like skill does.

## 3.3 The number of shots

The number of shots does not depend on the teams, so it needs an urn of its own. This is the tempo urn, which both teams share.

It would be simpler to use the match urns for this as well, but then the number of shots would depend on the teams. If the match urns were poured together, for example, and every red ball gave a shot, two good teams would have far more shots than two weak ones. No rule based on the colours in the match urns avoids this completely.

## 3.4 Who shoots

Both teams draw some balls from their match urns, and the one with the most red balls shoots. The number of balls they draw decides how much skill means. With one ball each, a weak team often wins the draw. With many, the better match urn nearly always does.

A team in the lead draws a few balls fewer, which gives it a smaller share of the shots. This is how the first effect of the score in section 2.4 enters the model.

## 3.5 How good the chance is

The xG of a shot should depend on both teams, and it should vary a lot from shot to shot. Both teams therefore draw again. The defending team's red balls cancel the attacking team's, and what is left, the surplus, goes into a shot urn. The share of red balls there is the xG, so the last draw, for a goal, needs no rule of its own.

The shot urn always holds some red and white balls from the start. Without them, a shot without a surplus would have an xG of 0, and there would be many of those. In real matches such shots have a low xG, but not zero.

Two kinds of chance are needed, because real xG has two groups. Most shots have an xG below 0.15, but there is also a smaller group between about 0.3 and 0.6. Those are the big chances, such as when a player is alone with the goalkeeper. No single shot urn gives both groups. A draw from the chance urn therefore decides which kind of chance it is, and each kind has its own shot urn.

The chance urn is also where the second effect of the score enters. When the team in the lead shoots, there are extra red balls in the urn, so it gets a big chance more often. Skill has no influence on this draw. A better team gets better chances of both kinds, but not more of them big.

## 3.6 How many balls

The number of balls has two effects that are easy to confuse. The number of balls an urn *holds* sets how finely it can be divided. A shot urn with 10 balls can only give xG in steps of 0.1, and one with 100 in steps of 0.01. The number of balls that are *drawn* sets how much luck there is. One ball is as random as a coin toss, while the red share of a large draw is close to that of the urn.

Because of this, the model can be both fine and random at the same time. Large urns give many possible values, and the size of the draws is then chosen to give the right amount of luck.

There is a limit to how random a draw can be. One ball per round is as much as the tempo urn can give, and the number of shots in real matches varies slightly more than that. Such a difference can only be removed with another layer of randomness (section 8.3).
