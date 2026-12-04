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
Intervention attaches. The shapes require an Investigation to have an Arm.
Whether a result is the study's or its only Arm's is left to the coder.

**The shapes read a group one step further.** An Observation's group is its
own Population where it states one, otherwise its Arm, otherwise the study. A
change over time or an association stays within one Arm or within the study;
a between-groups Finding needs two groups.

**The count check applies to the study as it does to an Arm.** An
Observation on the Investigation cannot count more units than the study, when
both count the same unit. Its Population is whoever was measured, as for an
Observation on an Arm, and is not checked against the study's.

**An Arm need not have an Observation.** The shapes used to require one.
Now that a result can belong to the study, a paper may report only pooled
figures, and a review may list a study's groups with no usable data for
them. The Arm is still a fact about the design.

**An Observation has one owner.** It belongs to one Arm, or to the study,
and never to two. The shapes and the example checks reject an Observation
listed under more than one.

**A study's Observation is not one Arm's in disguise.** If its Population is
one Arm's, or part of one Arm's and no other's, it is a measurement on that
Arm and is rejected on the Investigation. This mirrors the existing rule for
an Arm's Observation that rests on another Arm's Population. A Population
that several Arms share, as when the same people are in each, is not one
Arm's.

**A result that pools some of the Arms is the study's too.** Two treatment
Arms reported together against a control are not the whole study, and not
one Arm. The pooled Observation belongs to the Investigation and states the
Population it rests on. The links run downwards:

| Population | Is part of |
|------------|------------|
| The pooled group | The study's Population |
| Each pooled Arm's | The pooled group |
| Any other Arm's | The study's Population |

A pooled Population marked as part of each Arm's would say the opposite: the
units that are in both Arms, which is none.

## What it was tested on

- `examples/scale-extension.jsonld`: the pooled Arm and the "participants and
  partner bodies" Arm are gone. Their twenty Observations belong to the
  Investigation: the scores and attendance for all rounds, the seven
  knowledge areas, and three results in Nigeria that are about no one round.
  The study has six Arms where it had eight.
- The eight changes computed from those Observations had no comparison type
  and no name. They are changes over time and now say so. That was an
  omission in the example, not something the model prevented.
- `examples/pooled-arms.jsonld`: three Arms, two of them reported together
  against the third, with a Population on the study, on each Arm and on the
  pooled Observation.
- A snippet and figure in [shapes.md](shapes.md): two Arms and a whole-sample
  baseline figure.
- An Observation on the Investigation that counts more units than the study
  is rejected.

## Still open

- **Nothing checks a pooled Population is exactly the Arms it pools.** The
  link from each pooled Arm's Population to the pooled one is the only record
  of which Arms went in, and it is indirect.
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
