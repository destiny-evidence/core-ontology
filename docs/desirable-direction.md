# Proposal: Which way a Variable runs

Status: proposed, on branch `proposal/desirable-direction`. Builds on
[measurement-unit.md](measurement-unit.md). Adds one property and three
values.

## Where this comes from

A Cochrane review's study data states, for each outcome, whether more of it
is good or bad. A reader needs it to say which group an estimate favours: a
mean difference of -2 is good news for days in hospital and bad news for a
reading score. A record had nowhere to put it.

## What is added

`desirableDirection`, on a Variable. It takes one of three values:

| Value | Means |
|-------|-------|
| `higherIsBetter` | A higher value, or more events, is the better result |
| `lowerIsBetter` | A lower value, or fewer events, is the better result |
| `neitherIsBetter` | The Variable has no better direction: age, class size |

For a count of events, more of it means more events. Treatment failure is
`lowerIsBetter`.

It is about the measure. It says nothing about a result. The direction of an
effect is read from the estimate.

## It is the coder's claim

Papers seldom state the direction. That pain is worse than no pain goes
without saying. So this is usually the coder's reading of the measure, not a
figure taken from the page. That is true of much of a record: choosing
`Outcome` over `Characteristic` is a reading too.

A coder who is not sure leaves it out. A Variable with no direction says
nothing either way. `neitherIsBetter` is a claim in its own right: that
there is no better direction.

## Still open

- **Better for whom.** Weight gain is good in one trial and bad in another.
  The direction sits on the study's own Variable, so each study states its
  own. It does not help where one study's groups differ.
- **A best value in the middle.** Blood pressure and blood glucose are worse
  when too high and when too low. None of the three values fits. Leave it
  out.
