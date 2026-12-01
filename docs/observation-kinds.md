# Experiment: kinds of Observation

Not a proposal. A sketch to test against real papers. It replaces an earlier
sketch on this branch that made each number a node of its own.

## The problem

An Observation had one flat set of number properties: `n`, `mean`, `sd`, `se`,
`events` and a confidence interval. Nothing said which belonged together, so an
Observation could carry a mean and a count of events at once. A printed
percentage, a median and a range had nowhere to go. A confidence interval did
not say what it was an interval of.

## The change

The kind of measure decides which numbers an Observation holds. This is how
Cochrane's study data splits its rows.

| Class | For | Holds |
|---|---|---|
| `DichotomousObservation` | a measure each unit has or has not | `events`, `n`, `percentage` |
| `ContinuousObservation` | a quantity each unit has an amount of | `n`, `mean`, `sd`, `se`, `median`, `lowerQuartile`, `upperQuartile`, `minimum`, `maximum` |
| `Observation` | a measure whose kind the paper does not let you tell, or that is neither | `n` only |

All three take `confidenceIntervalLower`, `confidenceIntervalUpper` and
`confidenceLevel`. The class says what the interval is around: the mean of a
ContinuousObservation, the percentage of a DichotomousObservation.

The class follows the kind of measure, not whether a number was printed. An
Observation of smoking abstinence is a DichotomousObservation even when the
paper gives no figure for that group, so the same outcome has the same type
everywhere in a record and a reader can tell what could be pooled.

A record states the specific class only. A reader that wants every Observation
has to know the two subclasses are Observations.

## What a percentage means

`percentage` is the share of the Observation's own units that had the outcome,
from 0 to 100, as printed. It is always `events` out of `n`.

- Record what the paper prints. If it gives 12/40 (30%), record all three. If
  it gives only 30% and n = 40, record those two and leave `events` out.
- If the percentage is of some other group, such as those who answered the
  question, it belongs on an Observation of that group, with that group's `n`.
- Where all three are recorded they must agree to within one percentage
  point. This is the first check in the model that tests one printed number
  against another.

## What is not an Observation's number

The test for both subclasses is the same: **could you get this number by
counting or summarising the group's own units, with no model?**

These fail it, and have no home yet. Record them as gaps.

- a Kaplan-Meier probability of survival or of an event by a given time
- a weighted percentage from a survey
- an adjusted or least-squares mean
- a rate per person-year

They are figures about one group, but a method produced them. They are closer
to an estimate than to an Observation. Where they should go is the open
question this experiment is meant to size: how often do they occur?

## What the classes buy

- The shapes can say which numbers belong without SPARQL: a mean on a
  DichotomousObservation is rejected by class alone.
- A count above `n`, a percentage above 100, a percentage that disagrees with
  its count, and quartiles out of order are all rejected.
- A reader knows from the type whether two Observations can be pooled as
  risks or as means.

## What they cost

- Every existing Observation with a number must be retyped. The migration
  types by the numbers a version 1 result carried.
- Checks that ask for `Observation` must follow `rdfs:subClassOf`. The form's
  SHACL engine does not, so the shapes name all three classes as targets, and
  `sh:class evrepo:Observation` on `compares` will not accept a subclass there
  until that is dealt with.
- Five new properties on ContinuousObservation. This is still one property
  per kind of number; the next kind of summary a paper prints needs another.

## Known not to fit

- Ordinal and categorical measures: a count in each of several categories is
  several DichotomousObservations, one per category, with nothing tying them
  together.
- Counts of things that are not units of the group: 14 exacerbations among 40
  people is not `events` out of `n`.
- A measure with no stated unit. `mean` still does not say what it is a mean
  in.
