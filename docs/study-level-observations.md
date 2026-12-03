# Proposal: Observations that belong to the study

Status: proposed, on branch `proposal/study-level-observations`. Builds on
[characteristics.md](characteristics.md).

## The problem

Every Observation had to belong to an Arm. Three kinds of result have no Arm
to belong to, and each had been forced onto one made up for the purpose.

- **Results pooled across the Arms.** `scale-extension` reports scores for
  all four rounds together. They sat on a fifth Arm, "all rounds pooled",
  which looked like another independent group because nothing could say it
  was the other four together (open question 13).
- **Whole-sample figures.** The "all participants" column of a baseline table
  ([characteristics.md](characteristics.md) lists this as open).
- **Results about no group of units.** A memorandum signed with a ministry
  sat on an Arm called "participants and partner bodies" (open question 15).

All three are results about the study as a whole.

## The design

**`hasObservation` applies to an Investigation as well as an Arm.** Nothing
else is added.

| An Observation on | Is |
|-------------------|----|
| an Arm | A measurement on that group |
| the Investigation | A result about the study as a whole |

This follows what counts, Population and Setting already do: each can be
stated for the study, an Arm or an Observation.

**A study with one group keeps that group as an Arm.** Observations on the
Investigation sit beside its Arms, not in place of them. Otherwise a survey
could be written with one Arm or with none, and the Arm is where an
Intervention attaches. The example checks and the shapes both require an
Investigation to have an Arm.

**The shapes read a group one step further.** An Observation's group is its
own Population where it states one, otherwise its Arm, otherwise the study. A
change over time or an association stays within one Arm or within the study;
a between-groups Finding needs two groups.

**The count check applies to the study as it does to an Arm.** An
Observation on the Investigation cannot count more units than the study, when
both count the same unit. Its Population is whoever was measured, as for an
Observation on an Arm, and is not checked against the study's.

## What it was tested on

- `examples/scale-extension.jsonld`: the pooled Arm and the "participants and
  partner bodies" Arm are gone. Their twenty Observations belong to the
  Investigation: the scores and attendance for all rounds, the seven
  knowledge areas, and three results in Nigeria that are about no one round.
  The study has six Arms where it had eight.
- The eight changes computed from those Observations had no comparison type
  and no name. They are changes over time and now say so. That was an
  omission in the example, not something the model prevented.
- A snippet and figure in [shapes.md](shapes.md): two Arms and a whole-sample
  baseline figure.
- An Observation on the Investigation that counts more units than the study
  is rejected.

## Still open

- **Pooling some of the Arms but not all.** Two treatment Arms pooled against
  a control is not the whole study. The pooled Observation belongs to the
  Investigation and states a Population, and each pooled Arm's Population is
  marked as part of that one. It works with the terms there are, but it is
  indirect, and nothing checks that the pooled Population is exactly those
  Arms.
- **Nothing says which Arms a study-level result draws on.** `scale-extension`
  has 207 participants in Nigeria adopting digital tools, drawn from both
  Nigeria rounds to an unknown degree.
- **A whole compared with one of its parts passes as two groups.** A
  between-groups Finding that sets a study-level Observation against one
  Arm's has two groups by the rule above. So does a difference in differences
  that sets the study's change against one Arm's change. Change over time and
  association need one group, so they reject the mix.
  [population.md](population.md) has the same gap for an Arm and a subgroup
  inside it. Papers do report such comparisons, so they are not rejected.
- **This departs from the hackathon model,** in which every Observation
  belongs to an Arm.
- **Arm or study is a judgement at the edge.** A result for "all
  participants" in a two-arm trial is the study's. A result for the only
  group in a single-group study is that Arm's.
