# Proposal: Study factors, and Exposure beside Intervention

Status: proposed, on branch `proposal/study-factor-exposure`. Builds on the
name and description proposals. Adds four terms and gives `Intervention` a
parent.

## The problem

Many studies compare groups that nobody created by treating them: people
whose homes flooded and people whose homes did not, children exposed to a
heatwave in an exam year and children who were not. In a cohort or
case-control study the Arms are set apart by exposure, not by allocation.

The core has two places such an exposure could go, and neither fits.

- **`Intervention`** said "an active treatment, programme, policy or
  exposure, applied to an Arm". Nobody applies a flood. Coding one as an
  Intervention claims it was delivered, and a reader asking for interventions
  gets heatwaves.
- **`Variable`** is something an Observation measures. A flood that defines
  a group is not measured on each unit, and a Variable loses that it is what
  the study asks the effect of.

Domain vocabularies feel this first. The DESTINY climate and health
vocabulary has five schemes of exposures (extreme weather, climate drivers,
forcing agents, fossil fuels, health exposures) with no core class to code
them on.

## The design

**`Exposure` is a class beside `Intervention`,** and both are kinds of one
light parent, `StudyFactor`: what sets an Arm apart and what the study asks
the effect of. It is the I in PICO and the E in PECO.

```
StudyFactor            abstract: a record never uses it directly
├── Intervention       something someone applied: a programme, a policy
└── Exposure           something nobody applied: a flood, air pollution
```

| Kind | Example | Attached with |
|------|---------|---------------|
| `Intervention` | Music therapy sessions; a sugar tax | `hasIntervention` |
| `Exposure` | Home flooded; living near a motorway | `hasExposure` |

**The two are disjoint.** Something someone applied is an Intervention, even
if the paper calls it an exposure. Something nobody applied is an Exposure.
A programme given only to flooded households has one of each.

**Each has its own property,** and both are sub-properties of
`hasStudyFactor`. A record says which it means; a reader that wants anything
that sets an Arm apart asks for `hasStudyFactor`. Both properties go from an
Arm, because an Arm is a group the design creates, by allocation or by
exposure. A single-group study of flooded households keeps that group as an
Arm, as the core already asks.

**`StudyFactor` is abstract, and the shapes enforce it.** A node typed
`StudyFactor` alone, or typed both `Intervention` and `Exposure`, is
rejected. Without that rule people would code the parent, and readers would
not know which it was.

**It stops at one level.** `StudyFactor` has no parent, and the tests check
that it has none. It is a slot that evidence synthesis already names, not
the start of an upper ontology.

## An exposure that is measured is still a Variable

An exposure can be a property of a group or a measurement on each unit.

| What the paper reports | Where it goes |
|------------------------|---------------|
| Flooded households compared with unflooded ones | An `Exposure` on the flooded Arm |
| Each person's PM2.5 concentration, correlated with lung function | A `Variable` that an Observation measures, in an association |

The first sets a group apart and has no figures of its own. The second has a
value per unit and statistics. A study may have both: a flooded Arm, and
floodwater depth measured within it.

## Other options considered

- **Exposure as a subclass of Intervention.** Inherits "applied to an Arm",
  which is the claim that is false.
- **No parent class, only the shared property.** `hasStudyFactor` alone
  answers "what sets this Arm apart" with one class fewer. But the model then
  has no answer to "what kinds of study factor are there", and a domain
  vocabulary has nothing to put a new kind under.
- **One property with a union range** (`hasIntervention` ranging over
  Intervention or Exposure). Reads well but costs every tool: OWL needs
  `owl:unionOf`, SHACL needs `sh:or`, and form builders handle either badly.
  It also hides which one a record meant.
- **A broader upper-level parent** such as "Determinant". More general than
  the core needs, and a step towards an upper ontology.

## What it was tested on

- `examples/exposure-cohort.jsonld` (illustrative): flooded and unflooded
  households, an Exposure on one Arm and none on the other, and a risk ratio
  for probable depression a year later.
- The shapes accept an Arm with an Exposure, and an Arm with both an
  Intervention and an Exposure. They reject a bare `StudyFactor`, a node that
  is both, and an Exposure with no name.

## Still open

- **Which measured Variable is the exposure in an association.** Unchanged
  here; see [shapes.md](shapes.md), shape 5. An `Exposure` covers groups set
  apart by exposure, not this.
- **The name.** `StudyFactor` follows ISA-Tab's "study factor". "Determinant"
  and "Factor" were considered; the first is too broad and the second too
  vague.
- **Domain vocabularies that already defined their own Exposure** should
  subclass `evrepo:Exposure` and keep their IRIs, not declare an
  `owl:equivalentClass`, which would merge the two meanings both ways.
