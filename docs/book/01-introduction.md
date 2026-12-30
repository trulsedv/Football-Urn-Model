# 1. Introduction

> **Done.** See the status table in [README.md](README.md).

This book describes a model of football where a match is played by drawing red and white balls from urns. A good team has many red balls and a weak team has few. The draws decide how many shots there are, who takes them, how good they are and whether they go in.

The model is made to answer two questions. How good is each team, and how sure can we be of it? And how probable are a home win, a draw and an away win in the next match? A league table answers neither. It counts points, and points hold so much luck that a whole season is not enough to even it out (appendix B.4). The model looks at the shots instead, and at how good each of them was.

A game with urns has two advantages over a formula that is only fitted to results. Every rule can be understood and questioned by anyone who knows football, because each draw stands for something that happens in a match. The game is also simple enough that all its probabilities can be calculated exactly. It can therefore be run backwards: from the shots of real matches to how many red balls each team probably has.

The answer to the first question is a probability for every number of red balls a team could have. The answer to the second follows from it. In matches played by the model's own rules, both are close to what they should be (chapters 5 and 6). In a season of the Premier League that the parameters were not fitted to, the model's probabilities agreed with what happened, and they were clearly better than giving every match the same three probabilities. They were also slightly better than those of Elo, a well-known rating system, but one season is not enough to be sure of that (chapter 8).

The model is deliberately simple. Each simplification is stated where it is made, and chapter 9 gathers them and says what they cost.

The book follows one line from idea to test. Chapter 2 says how football is assumed to work, and chapter 3 how that became a game with urns. Chapter 4 gives the rules and works out what they lead to. Chapter 5 goes from the shots of a match to the skill of the teams, and chapter 6 from skill to the next match. Chapter 7 describes how the number of balls is chosen, and chapter 8 does it with ten seasons of real matches and tests the result. The appendices show how the calculations are done, the evidence behind the chapters and a list of the symbols.
