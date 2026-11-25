# Proposal: Population, Setting and a thinner Context

Status: proposed, on branch `proposal/record-builder`. Builds on
[population-and-dropout.md](population-and-dropout.md) and replaces its
inheritance rule.

## The problem

Building a form from the shapes made two things plain.

- **Context was nearly empty.** It held `timePoint` and nothing else, so the
  population and the setting ended up in an Arm's free-text description or
  nowhere.
- **Contexts were connected by position.** A Context on an Observation was to
  be read as adding to, or replacing, the one on its Arm and its
  Investigation. Nothing in the data says so, no shape can check it, and
  reviewers read the rule two ways.

## The design

**Who was studied is a `Population`, and it follows the structure of the
study.**

| `hasPopulation` on | Points to |
|--------------------|-----------|
| Investigation | Everyone or everything the study enrolled |
| Arm | The units allocated to that Arm |
| Observation | The units that measurement rests on, stated only when they are fewer than or different from the Arm's |

**`subPopulationOf` links each to the one above it.** An Arm's Population is
part of the study's; the Population of an Observation that rests on an
analysed subset is part of its Arm's.

```
Investigation --hasPopulation--> Study participants (87)
     |                                  ^
   hasArm                               | subPopulationOf
     v                                  |
    Arm ---------hasPopulation----------+   (one Arm, the whole sample)
     |                                  ^
 hasObservation                         | subPopulationOf
     v                                  |
 Observation ----hasPopulation--> Analysed participants (45)
```

The narrowing from study to Arm to measurement is stated in the data. Where
two neighbouring levels both state a Population, the shapes and the example
tests require the lower one to be the same Population or a sub-population of
it, and reject a Population that is part of itself.

**Where and when is a `Context`.** It points to a `Setting` with
`hasSetting` and states a `timePoint`. It no longer says who. Contexts are
not linked to one another, and where one sits in a record implies nothing.

**`Population` and `Setting` are classes,** each with a `name` and a
`description`, so they are described once and reused, and so a domain
vocabulary has somewhere to attach coded values: an age band to a
Population, a country to a Setting.

**`unitOfAnalysis` sits beside `n`,** on an Investigation, an Arm or an
Observation, and says what that count counts. The rule that an Observation
cannot count more units than its Arm applies only when the two counts state
the same unit, or neither states one.

## Why Population is not on Context

An earlier draft put `hasPopulation` on Context and linked Contexts with
`subContextOf`. Two things were wrong with it.

- **Time is shared across Arms and population is not.** `post-test` is one
  Context used by every Arm in a trial. It could not also name one Arm's
  Population, so a coder had to choose between sharing the time and stating
  who. With Population on the Arm, the time Context stays shared.
- **There would be two ways to say the same thing.** With `hasPopulation` on
  both an Arm and a Context, an Arm's population could be written directly or
  through its Context. [shapes.md](shapes.md) exists to stop that.

What `subContextOf` was used for was always a statement about people: these
45 are among those 87. `subPopulationOf` says that directly.

## What follows from it

- **The catalogue counts time points.** A change-over-time Finding needs two
  distinct `timePoint` values, where it used to need two distinct Context
  nodes. The cost: `timePoint` is free text, so "post-test" and "Post test"
  count as two.
- **Subgroups have two homes.** [shapes.md](shapes.md) says compared
  subgroups are Arms. A subgroup that is only described, not compared, can
  now be an Observation's Population. The rule for coders: if a Finding
  compares it, make it an Arm.

## What it was tested on

- `examples/analysed-subset.jsonld`: the study and its single Arm share one
  Population; the two Observations point at a sub-population of 45.
- `examples/scale-extension.jsonld`: the study states a Population, a Setting
  and its period; each count states its unit.

## Still open

- **`n` may belong on Population.** The three counts are the sizes of the
  three Populations. Moving `n` and `unitOfAnalysis` there would make dropout
  a comparison along `subPopulationOf` with no rule about position at all.
  Not done: [population-and-dropout.md](population-and-dropout.md) argues for
  keeping `n` beside the mean and standard deviation it qualifies, and an
  Observation with no Population of its own would have nowhere to put it.
- **An Arm and its Population say nearly the same thing.** An Arm is "a group
  of units". Open question 3 in [observation-model.md](observation-model.md)
  is narrowed, not closed.
- **An Observation with no Population is read as resting on its Arm's.** That
  is what "a measurement on an Arm" means, and it is reached by a link, but
  it is still something a reader has to know.
- **Narrowing is checked by link, not by meaning.** Nothing verifies that a
  sub-population's description really describes part of the broader one.
- **Settings are not nested.** A school within a district within a country
  is three unrelated Settings.
- **Per-Arm Populations and Settings in `scale-extension`** are still in Arm
  descriptions; the example was left as it is to keep this change small.
- **`informedBy`** still points an Adjustment at a Context. With population
  characteristics now on Population, it probably points at the wrong class.
