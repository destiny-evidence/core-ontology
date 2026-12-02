# Proposal: counts at study, Arm and Observation level

Status: proposed, on branch `proposal/population-and-dropout` against the
version 2 pre-release.

## The problem

Version 2 lets only an Observation carry a count (`n`). A paper usually
reports more than that: how many units were in the study, how many in each
group, and how many each result rests on. The first two had nowhere to go
except free text.

## The change

`n` can be stated at three levels.

| `n` on | Counts |
|--------|--------|
| Investigation | The units in the study |
| Arm | The most units that Arm had, normally those allocated to it or enrolled in it |
| Observation | The units that measurement rests on |

Each is recorded as the paper reports it. Nothing else changes: where a
Context can be stated is not touched.

## What this does and does not give you

It lets the counts a paper reports be collected in a structured place. That
is the whole of it.

It is not a way of measuring attrition. The gap between an Arm's count and an
Observation's can suggest that units were lost, but it cannot be relied on as
a measure:

- **The stage a count was taken at is not recorded.** An Arm's `n` may be the
  number randomised, the number who started, or the number at baseline. Papers
  often give only one of these and do not always say which.
- **Counts are not reconciled across levels.** The study's count need not
  equal the sum of its Arms'. Units lost between enrolment and allocation are
  not identified.
- **A difference is not explained.** Units may have withdrawn, been excluded
  from an analysis, or simply not been measured on that occasion. The record
  does not say which, so "attrition" is the most that can be inferred, not
  "dropout".
- **Counts may not be of the same thing.** An Arm may count people and an
  Observation count test items or sites. `unitOfAnalysis` records what each
  count counts; see [unit-of-analysis.md](unit-of-analysis.md).

Collecting the counts consistently is what would let attrition be worked out
later, once the stage and the unit can also be recorded.

## The one check

The tests reject an example where an Observation counts more units than its
Arm. This is a sanity check that catches a mis-stated count. It follows from
an Arm's `n` being the most units the Arm had. It applies only where both
counts are of the same unit, or neither says. It says nothing about how many
were lost or why.

## Why `n` stays on the Observation

The count belongs with the mean and standard deviation it qualifies.

## What it was tested on

- `examples/analysed-subset.jsonld`: a source that gives a study sample of 87
  and a correlation computed on 45.
- `examples/scale-extension.jsonld`: each workshop round's attendance is a
  count on its Arm, not a sentence in its description.
