# Training, validation and test

This note says how chapters 7 and 8 and appendix B.2 of the book should treat training, validation and test.

## Method (chapter 7)

**The split** is by season, in time order: the last season is the test set, the season before it the validation set, and
all earlier seasons the training set. The inference runs through all three, so the skill distributions carry over from
one set to the next.

**Training** fits the parameters. Two are added to those of section 7.7: the mean and the standard deviation of the
starting distribution that every promoted team gets. Promoted teams' first matches count in the error, since they say
the most about these two.

**Validation** is for the hyperparameters and for changes to the model. The weight $\lambda$ is chosen by the score that
the test uses.

**The test** compares the urn model with Elo and with fixed league-wide result rates, one at a time. A model's score for
a match is the log of the probability it gave to the outcome that happened. The best average score goes to the true
probabilities, so a model cannot gain by exaggerating. For each match, $\Delta$ is the urn model's score minus the
other model's. The result of the test is the mean of $\Delta$ over the $R = 380$ matches of the test season, with the
accuracy

$$
d = z \, \frac{s_\Delta}{\sqrt{R}},
$$

where $s_\Delta$ is the standard deviation of $\Delta$ over the same matches and $z$ sets the confidence level; for
example, $z = 1.96$ gives 95%. If the mean is above $d$, the urn model is significantly better; if it is below $-d$, the
other model is. In between, the test cannot tell them apart.

## Results (chapter 8)

The test is reported as the mean of $\Delta$, $s_\Delta$, $d$ and the conclusion, once against Elo and once against the
fixed rates.

## Trainability study (appendix B.2)

The study shows what the data is enough for. It simulates as many seasons as the real data has and splits them in the
same way. It reports which parameters the training recovers, what the validation season can tell apart, and how large
$d$ is with one test season. Whether that is good enough is then a judgement.

## What this replaces

In section 7.9, the log score replaces the ranked probability score. There and in chapter 8, Elo replaces the bookmaker
odds. In section 7.6, promoted teams' first matches are no longer left out. In M6 of the
[milestone plan](milestone-plan.md), the comparison method is no longer open, and the test set is one season.

## Open

Three points are not decided: the value of $z$; whether other teams' first matches are left out of the error (section
7.6); and whether the training error keeps the ranked probability score (sections 7.4 and 7.5).
