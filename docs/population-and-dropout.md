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

A Context lower down adds to or replaces what is stated above it. An
Observation's Context need only say what differs, and an Observation with
nothing specific to say needs none.

**Not on a version 2 Finding.** `Finding` remains in the domain of
`hasContext`, but only so that version 1 records, which state the Context
once on the Finding, stay valid. Removing it would make every such record
wrong. A Finding that compares Observations takes its Context from them, and
often spans more than one. The tests reject an example that states a Context
on a Finding using `compares`.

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

The count belongs with the mean and standard deviation it qualifies, and it
is where version 1 records already have it. Moving it to the Context would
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
- **What a unit is.** In the SCALE paper an Arm counts attendances and its
  score Observations count knowledge areas. The check compares them anyway.
- **Inheritance is a reading rule, not logic.** A reader has to apply "the
  most specific Context wins"; nothing in the ontology enforces it. The SHACL
  shapes will need the same rule.
- **Domain properties on Finding** such as ESEA's `sampleSize` and
  `attrition`. These become redundant with the counts and are for the ESEA
  owners to retire.
