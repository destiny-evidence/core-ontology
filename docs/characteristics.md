# Proposal: Characteristics

Status: proposed, on branch `proposal/characteristics`. Builds on
[population.md](population.md). Adds one term.

## The problem

A paper's baseline table reports the mean age of each group, the share of
girls, and so on. These are statistics, so they fit an Observation. But
[observation-model.md](observation-model.md) says that to list what a study
found, a reader reads its Observations. Mean age would then show up as
something the study found, and nothing tells it apart from an outcome.

## The design

**`Characteristic` is a kind of `Variable`,** beside `Outcome`. It is a
Variable that describes who was studied and is not an outcome of the study:
age, sex, prior attainment.

| Kind of Variable | Example |
|------------------|---------|
| `Outcome` | Reading score |
| `Characteristic` | Age; sex |
| `Variable`, neither | An exposure or predictor, such as the personality trait in `analysed-subset` |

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

## How a reader tells a result from a description

A result is an Observation that takes part in a Finding or measures an
Outcome. An Observation of a Characteristic that no Finding compares
describes the group and is not a result.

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
- **Characteristics with several categories.** Ethnicity across five groups
  is five Observations, a limit of Observation and not of this proposal.
- **Which Population an Observation of a Characteristic describes** follows
  the same rule as any other: its own, if it states one, otherwise its
  Arm's.
