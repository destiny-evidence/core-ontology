# Proposal: unit of analysis

Status: proposed, on branch `proposal/unit-of-analysis`. Builds on
[core-shapes.md](core-shapes.md). Adds one term.

## The problem

`n` is a count of units, and nothing says what a unit is. In
`examples/scale-extension.jsonld` an Arm's `n` is 307 attendances and its
score Observations have an `n` of 7, the knowledge areas the paper averaged
over. The rule that an Observation cannot count more units than its Arm
compared the two anyway, and passed only because 7 is less than 307.

This is open question 11 in [observation-model.md](observation-model.md), and
the "counts may not be of the same thing" limit in [counts.md](counts.md).

## The design

`unitOfAnalysis` is a free-text property on an Investigation, an Arm or an
Observation: wherever `n` can be stated. It says what that count counts:
pupils, schools, households, attendances.

It sits beside the count, not on the time point. In `scale-extension` the
Observations that share the "pre-training" TimePoint count knowledge areas
in one place and workshop rounds in another, so a unit stated for the time
would be wrong for some of them.

The rule that an Observation cannot count more units than its Arm now applies
only when the two state the same unit, or neither states one. Knowing the
unit is one of the things that would be needed before a gap between two counts
could be read as attrition; see [counts.md](counts.md).

## What it was tested on

- `examples/scale-extension.jsonld`: the study and its Arms count
  attendances; the score Observations count knowledge areas.
- `examples/analysed-subset.jsonld`: every count is of participants, so the
  rule still applies.
- A new test: seven test items on an Arm of ten pupils is accepted.

## Still open

- **Free text.** "pupil" and "pupils" are different units to the check. A
  short scheme of common units would fix that.
- **Clusters.** `clusterCount` already counts clusters on an Observation. A
  paper that reports an Arm as "20 schools" can state that as `n` with a unit
  of "school", or as a cluster count; the two are not reconciled.
- **The unit of the value.** That a score is a percentage still has no home
  (open question 10).
