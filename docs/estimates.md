# Experiment: estimates of one group

Not a proposal. A sketch to test against real papers. It builds on
[kinds of Observation](observation-kinds.md).

## The problem

Some figures about one group cannot be got by counting or summarising its
units. A method produced them:

- a Kaplan-Meier probability of an event by a given time
- an adjusted or least-squares mean
- a weighted percentage from a survey
- a rate per person-year

They had no home. In two papers coded three times each there were 48 of them:
36 adjusted means in Dijkstra 1998, and the 12 Kaplan-Meier figures that are
the primary outcome of Martinez 2011.

## The change

`Estimate` is a figure a method produced. It has two kinds, told apart by
what the estimate is about.

| Class | About | Belongs to | Link |
|---|---|---|---|
| `EffectEstimate` | a comparison | a Finding | `hasEffectEstimate` |
| `GroupEstimate` | one group | an Observation | `hasEstimate` |

What any estimate has is now on `Estimate`: `pointEstimate`, `standardError`,
`variance`, the confidence interval and its level, `hasAdjustment`,
`estimateSource`, `name` and provenance. What only a comparison has stays on
`EffectEstimate`: `effectSizeMetric`, `derivedFrom`, `baselineAdjusted`,
`clusteringAdjusted`.

A GroupEstimate is on the same measure, group and time as its Observation. It
sits beside whatever raw figures the Observation holds, and an Observation may
have several.

```json
{ "@type": "DichotomousObservation", "n": 80, "events": 22,
  "hasEstimate": { "@type": "GroupEstimate",
    "name": "Kaplan-Meier probability of relapse, %",
    "pointEstimate": 31,
    "confidenceIntervalLower": 21, "confidenceIntervalUpper": 43 } }
```

The Observation says 22 of 80 relapsed. The estimate says the paper's figure
is 31%. The record no longer implies that 22/80 is the result.

An adjusted mean says what it was adjusted for in the same way an adjusted
effect does:

```json
{ "@type": "ContinuousObservation",
  "hasEstimate": { "@type": "GroupEstimate", "name": "Adjusted mean",
    "pointEstimate": 4.1, "standardError": 0.3,
    "hasAdjustment": [ { "@type": "Adjustment", "name": "Age" } ] } }
```

A full record is in `examples/group-estimates.jsonld`.

## Rules

- A GroupEstimate has a name and exactly one point estimate.
- A Finding's estimate is an EffectEstimate; an Observation's is a
  GroupEstimate. The shapes check this by class.
- The test for which side a figure goes on is unchanged: **could you get it by
  counting or summarising the group's own units, with no model?** If yes, it
  is the Observation's own number. If no, it is a GroupEstimate.

## Why named for the group, not the model

An EffectEstimate is usually a model's output too: an adjusted odds ratio
comes from a regression. "Model" would not separate the two kinds. What
separates them is what the estimate is about.

## What Findings compare

In the papers coded so far, no Finding is built from a GroupEstimate. A hazard
ratio or a log-rank test works on the event times, not on the two
Kaplan-Meier probabilities; a regression coefficient comes out of the same
model as the adjusted means, not from them. So a Finding still `compares`
Observations, to say which groups and measure it is about, and its own
EffectEstimate carries its method.

This will not hold everywhere. A difference in Kaplan-Meier survival at five
years, or in median survival, is a Finding built on group estimates. Nothing
here lets a Finding say which of an Observation's figures it used.

## Known weaknesses

- **Nothing stops a raw mean being recorded as a GroupEstimate.** A mean is an
  estimate in the statistical sense. Only the test above keeps the checked
  slots in use, and two coders disagreed on that test for 28 numbers.
- **What quantity it is lives in free text.** For most, the Observation's
  class says it: a probability on a DichotomousObservation, a mean on a
  ContinuousObservation. A rate fits neither. The unit is in the name too.
- **The method is half covered.** A regression adjustment is an Adjustment.
  Kaplan-Meier and survey weighting are not adjustments for anything, so they
  are only a name.
- **An Observation with nothing but an estimate is an extra node.** Where a
  paper prints only adjusted means, each one is an empty Observation with one
  child.
- **Estimate itself can be typed.** Nothing but convention stops a record
  using the bare class.
