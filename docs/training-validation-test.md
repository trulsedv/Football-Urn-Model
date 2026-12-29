# Training, validation and test

This note says how chapters 7 and 8 and appendix B.2 of the book should treat training, validation and test.

## Method (chapter 7)

The data is split by season, in time order. The last season is the test set, the season before it is the validation set,
and all earlier seasons are the training set. The inference runs through all three, so the skill distributions carry
over from one set to the next.

The parameters are fitted on the training set, and the training error keeps the ranked probability score (sections 7.4
and 7.5). The starting distributions are fitted too, so all first matches count in the error.

The starting distributions add parameters to those of section 7.7. The 20 teams of the first season share one standard
deviation, and each team's mean is one of three values: high, mid or low. The search of section 7.8 fits which of the
three a team gets, by moving it one value up or down at a time. The teams promoted later share one mean and one standard
deviation of their own.

The validation set is used to choose the hyperparameters and to judge changes to the model. The weight $\lambda$ is
chosen by the same score as in the test.

The test compares the urn model with two others, Elo and fixed league-wide result rates, one at a time. For each match,
a model's score is the log of the probability it gave to the outcome that happened. The best average score goes to the
true probabilities, so a model cannot gain by exaggerating.

The two models are compared by the difference between their scores in each match, called $\Delta$:

$$
\Delta = \log p_\text{urn} - \log p_\text{other},
$$

where $p_\text{urn}$ and $p_\text{other}$ are the probabilities that the urn model and the other model gave to the outcome
that happened. $\Delta$ is positive in a match where the urn model gave it the higher probability.

The result of the test is the mean of $\Delta$ over the $R = 380$ matches of the test season. The accuracy of this mean
is

$$
d = z \, \frac{s_\Delta}{\sqrt{R}},
$$

where $s_\Delta$ is the standard deviation of $\Delta$ over the same matches, and $s_\Delta / \sqrt{R}$ is the standard
deviation of the mean. $z$ is the number of standard deviations of the mean that $d$ spans, and it sets the confidence
level. It is set to $z = 1$, which gives 68%, since the test only has to give an indication.

A mean above $d$ indicates that the urn model is better, and a mean below $-d$ that the other model is. In between, the
test cannot tell the two models apart.

## Results (chapter 8)

Chapter 8 reports the result of the test: the mean of $\Delta$, its standard deviation $s_\Delta$, the accuracy $d$ and
the conclusion, once against Elo and once against the fixed rates.

## Trainability study (appendix B.2)

The trainability study shows what the data is enough for. It simulates as many seasons as the real data has and splits
them in the same way. It then reports which parameters the training recovers, what the validation season can tell apart,
and how large $d$ is with one test season. Whether that is good enough is a judgement made from these results.

## What this replaces

The note changes three places in the current text. In section 7.9, the log score replaces the ranked probability score,
and Elo replaces the bookmaker odds, which also applies to chapter 8. In section 7.6, the starting distributions are
fitted, and no first matches are left out. In M6 of the [milestone plan](milestone-plan.md), the comparison method is no
longer open, the test set is one season, and the test gives an indication instead of a significant result.

## Open

One point is not decided: whether the three values of the mean are fitted or fixed by design.
