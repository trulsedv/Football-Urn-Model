# 3. From theory to model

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

The xG of a shot should vary a lot from shot to shot, and a better team should have better chances. The model does this in two steps: skill decides what kind of chance the team gets, and luck decides how good a chance of that kind is.

Two kinds of chance are needed, because real xG has two groups. Most shots have an xG below 0.15, but there is also a smaller group between about 0.3 and 0.6. Those are the big chances, such as when a player is alone with the goalkeeper.

To decide the kind, both teams draw from their match urns again. If the shooting team gets the most red balls, it gets a big chance, and otherwise an ordinary one. Only about one shot in eight is a big chance in real matches, so the shooting team draws fewer balls than the defending team. A better team gets big chances more often, against a weak defence most of all.

This is also where the second effect of the score enters. When the team in the lead shoots, the defending team draws a few balls fewer, so the leading team gets a big chance more often.

Each kind of chance has its own urn, and a draw from it decides how many red balls the shot urn gets. The share of red balls there is the xG, so the last draw, for a goal, needs no rule of its own. Both urns can give any xG from 0.01 to 0.99, but the big-chance urn usually gives more. A big chance can still turn out poor, and an ordinary one good.

It would be simpler if each kind of chance always had the same number of red balls, but then only two values of xG could occur, and real shots have all values. Drawing a fixed number of balls would give more values, but far less spread than real chances have. The draw therefore goes on until a second white ball comes. Section 4.7 shows how large a spread that gives.

Skill never changes how good a chance of a given kind is. It only changes how often the team gets a big one. This has an important consequence: the higher the xG of a shot, the more it says that the shooting team is good. That is what we should expect of football, and section 5.5 shows that it always holds in the model. An earlier version let skill add red balls to the shot urn instead. Shots with an xG between the two kinds of chance were then so improbable that they looked like proof of a very good team, while a slightly better shot did not.

## 3.6 How many balls

The number of balls has two effects that are easy to confuse. The number of balls an urn *holds* sets how finely it can be divided. A shot urn with 10 balls can only give xG in steps of 0.1, and one with 100 in steps of 0.01. The number of balls that are *drawn* sets how much luck there is. One ball is as random as a coin toss, while the red share of a large draw is close to that of the urn.

Because of this, the model can be both fine and random at the same time. Large urns give many possible values, and the size of the draws is then chosen to give the right amount of luck.

There is a limit to how random a draw can be. One ball per round is as much as the tempo urn can give, and the number of shots in real matches varies more than that. Such a difference can only be removed with another layer of randomness (section 8.3).
