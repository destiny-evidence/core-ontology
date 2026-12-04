# Proposal: Characteristics

Status: proposed, on branch `proposal/characteristics`. Builds on
[population.md](population.md). Adds one term.

## The problem

A paper's baseline table reports the mean age of each group, the share of
girls, and so on. These are statistics, so they fit an Observation. But
nothing then tells a figure that describes the sample apart from one the
study set out to measure. Mean age sits beside the reading score, and a
reader listing a study's Observations gets both.

## The design

**`Characteristic` is a kind of `Variable`,** beside `Outcome`. It is a
Variable that describes who was studied and is not an outcome of the study:
age, sex, prior attainment.

| Kind of Variable | Example |
|------------------|---------|
| `Outcome` | Reading score |
| `Characteristic` | Age; sex |
| `Variable`, neither | An exposure measured on each unit, or a predictor, such as the personality trait in `analysed-subset`. An exposure that sets a group apart is an `Exposure` on the Arm: see [study-factors.md](study-factors.md) |

**The two are disjoint.** A Variable is the measure as one study used it, not
the shared concept, so within a record it is an outcome or a characteristic
and never both. Age being an outcome in some other study is a different
Variable in a different record.

**A baseline score is not a Characteristic.** It is an Observation of the
Outcome at an earlier time point, which is what the change-over-time shape in
[shapes.md](shapes.md) already expects. Where a figure is printed in the
paper says nothing about what kind of Variable it is.

**What defines membership goes on the Population; what was measured about
the members is an Observation.**

| Kind of fact | Example | Where it goes |
|--------------|---------|---------------|
| Defines who is in the group | Year 2 pupils in four primary schools | `Population` |
| Measured about the group | Mean age 6.8 (SD 0.4); 31 of 60 girls | An Observation of a `Characteristic` |

**A Characteristic can still appear in a Finding.** A baseline balance test
compares Arms on age, and an association study may relate age to an outcome.
Neither makes age an outcome.

## Choosing between them

The type of the Variable is all that separates the baseline table from the
rest: a reader who wants one or the other filters on it. Nothing else in the
record changes, and an Observation of a Characteristic stays what it is
whether or not a Finding compares it.

To choose, ask why the authors measured it. To describe the sample:
`Characteristic`. To answer their question: `Outcome`. Neither, such as an
exposure or a predictor: plain `Variable`. This is a judgement about what the
study was for, and it will be disputed at the edges. A variable used only to
split the sample into subgroups is one such edge.

## What it was tested on

- `examples/baseline-characteristics.jsonld` (illustrative): age and sex as
  Characteristics, the reading score at baseline as an Observation of the
  Outcome, and a balance test on age.
- A Variable typed as both an Outcome and a Characteristic is rejected by the
  shapes, and the example tests check that none is.

## Still open

- **Adjustment.** "Adjusted for age" refers to a Characteristic, and
  "adjusted for baseline score" to the Outcome's baseline Observation. Today
  an Adjustment has a `name` and may point at a Population with `informedBy`. It
  should be able to point at the Variable, or the Observation, it used. Not
  changed here.
- **Whole-sample figures need an owner.** Observations belong to Arms, so
  "mean age of the full sample" needs a pooled Arm (open question 13).
  Addressed by the proposal in
  [study-level-observations.md](study-level-observations.md).
- **A category is hidden in a name.** The example writes sex as a
  Characteristic named "Girls", with 31 of 60. Nothing says the Variable is
  sex, that the category is female, or that there are only two, so a reader
  cannot work out the boys without knowing what the name means. Ethnicity
  across five groups is five unrelated Characteristics, with nothing to say
  they are categories of one Variable or should add up to `n`. Writing the
  other sex as well would not help: it would be one more unrelated
  Characteristic, and a figure the paper may not have printed. What is
  missing is a way to say that an Observation is of one category of a
  Variable. That is a limit of Observation and needs its own proposal.
- **Which Population an Observation of a Characteristic describes** follows
  the same rule as any other: its own, if it states one, otherwise its
  Arm's.
