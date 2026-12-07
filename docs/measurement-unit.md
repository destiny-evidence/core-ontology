# Proposal: The unit a Variable is measured in

Status: proposed, on branch `proposal/measurement-unit`. Builds on
[observation-kinds.md](observation-kinds.md). Adds one term.

## Where this comes from

A Cochrane review's study data was converted into this model and back. Each
outcome there states its unit, and a record had nowhere to put it. Until now
a unit went into the Variable's name ("Age in years") or its description.

## What is added

`measurementUnit`, on a Variable: what this study recorded it in.

```json
{ "@type": "Outcome", "name": "English letter fluency",
  "measurementUnit": "letters per minute" }
```

It sits on the study's own Variable. Two studies may record the same thing in
different units, and the unit is part of how that study measured it. Every
Observation of the Variable is in that unit.

It is text, as the paper gives it: "days", "mmHg", "points". It is not a link
to a vocabulary of units. Papers do not use one, and many units here, such as
points on a named scale, have no entry in any.

It is not `unitOfAnalysis`. One says what a value is measured in; the other
says what a count counts.

## Still open

- **A study that reports one measure in two units.** It has two Variables,
  one for each. Nothing links them.
- **A unit on a dichotomous measure.** Nothing stops one being stated. It
  rarely means anything.
