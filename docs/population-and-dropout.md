# Proposal: populations and dropout

Status: proposed, on branch `proposal/population-and-dropout` against the
version 2 pre-release. Independent of the other proposals.

## The problem

Version 2 attaches a Context only to an Observation, and a count (`n`) only to
an Observation. So:

- The whole study population is never described. It can only be inferred from
  the Observations.
- Dropout and exclusions are invisible. An Observation says how many units it
  rests on, and nothing says how many there were to begin with.
- Population and setting are repeated in every Observation's Context, because
  each Context also carries the time point.

## The design

**A Context can be stated at any level.**

| On | It describes |
|----|--------------|
| Investigation | The whole study population and setting |
| Arm | The units allocated to that Arm |
| Observation | What was specific to that measurement, such as its time point |

Each Context stands on its own. An earlier draft said that a Context lower
down "adds to or replaces" what is stated above it. Review found that rule
hard to enforce and open to two readings (most specific Context wins, or most
specific value wins), so it is withdrawn: where a Context sits implies
nothing. Who was studied is now a `Population` on the Investigation, the Arm
or the Observation, each linked to the broader one with `subPopulationOf`.
See [context.md](context.md).

**Not on a Finding.** A Finding takes its Context from what it compares, and
often spans more than one, so `Finding` is not in the domain of `hasContext`.

**A count can be stated at any level.**

| `n` on | Counts |
|--------|--------|
| Investigation | Units enrolled in the study |
| Arm | Units allocated to that Arm |
| Observation | Units that contributed to that measurement |

Dropout for a measurement is the Arm's count minus the Observation's. Nothing
new is needed to record it, and it cannot contradict the counts it is derived
from. The tests reject any example where an Observation counts more units
than its Arm.

### Why `n` stays on the Observation and not its Context

The count belongs with the mean and standard deviation it qualifies. Moving
it to the Context would
also make every Context unique to one Observation, when the point of this
proposal is to let Contexts be shared and short.

## What this settles

From the open questions in [observation-model.md](observation-model.md):

- **2, Context repeats for every time point.** The shared part moves up to the
  Arm or Investigation.
- **3, population appears twice.** Population is always described by a
  Context; an Arm points to one.

## What it was tested on

- `examples/analysed-subset.jsonld` — a study of 87 where the reported
  correlation rests on 45.
- `examples/scale-extension.jsonld` — each round's attendance is now a count
  on its Arm, not a sentence in its description.

## Not covered

- **Why units were lost** (withdrew, excluded, missing data) and the stages of
  a participant flow diagram. Only the counts are recorded.
- **What a unit is.** Addressed in [context.md](context.md): `unitOfAnalysis`
  sits beside each count, and counts of different units are not compared.
- **Domain properties on Finding** such as ESEA's `sampleSize` and
  `attrition`. These become redundant with the counts and are for the ESEA
  owners to retire.
