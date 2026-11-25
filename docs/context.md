# Proposal: a fuller Context, linked explicitly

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

**A Context states who, where and when.**

| Property | Points to |
|----------|-----------|
| `hasPopulation` | A `Population`: who or what was studied |
| `hasSetting` | A `Setting`: country, region, type of institution |
| `timePoint` | When, relative to the study (free text, unchanged) |

All are optional. `Population` and `Setting` are classes of their own, each
with a `name` and a `description`. A first draft held them as strings on the
Context; they became classes for three reasons:

- **They are described once and reused.** The pre-test and post-test Contexts
  of one Arm point at the same Population. As strings the text would be
  typed twice, and two spellings would read as two populations.
- **Domain vocabularies have somewhere to attach.** An age band belongs to a
  Population and a country to a Setting. On a Context they would sit beside
  the time point, with nothing to say which they describe.
- **Records can be joined on them.** Two Arms with the same Setting node are
  in the same place by statement, not by matching text.

**A Context says only what it states.** Where it sits in a record implies
nothing. To learn who an Observation rests on, follow the record: the
Observation's own Context, and the Arm that holds it and that Arm's Context.
Each of those is a link in the data.

**`subContextOf` is the one way a Context draws on another.** It says the
narrower Context lies within the broader: its population is that population
or part of it, its setting within that setting, its time within that time.
What the broader one states therefore holds for the narrower because of what
the link means, not because of a reading rule. A sub-context may narrow and
may not contradict, so there is never a question of which value wins.

```
study     hasPopulation -> Study participants
  ^
  | subContextOf
analysed  hasPopulation -> Analysed participants (the 45 the correlation rests on)
```

A Context may lie within more than one other, and the chain must not loop
back on itself. Both the shapes and the example tests check that.

**`unitOfAnalysis` sits beside `n`,** on an Investigation, an Arm or an
Observation, and says what that count counts. It is not on Context. In
`scale-extension` the Observations that share the "pre-training" Context
count knowledge areas in one place and workshop rounds in another, so a unit
stated on the Context would be wrong for some of them. The rule that an
Observation cannot count more units than its Arm now applies only when the
two counts state the same unit, or neither states one.

## What follows from it

- **Two ways to say who an Observation rests on, and a rule for choosing.**
  Where every Arm is measured at the same times and the paper describes the
  population once, share one Context per time point across the Arms, as
  `two-arm-trial` does. Where Arms differ in population or setting, give each
  Arm's Observations Contexts of their own that point at that Arm's
  Population, and reuse the Population node across time points. A shared
  time Context cannot also name one Arm's Population.
- **The catalogue counts time points.** A change-over-time Finding needs two
  distinct `timePoint` values, where it used to need two distinct Context
  nodes. Two Contexts that differ only in Population no longer pass as two
  times. The cost: `timePoint` is free text, so "post-test" and "Post test"
  count as two.
- **A Context may be empty of core properties.** No rule requires one,
  because a record coded with a domain vocabulary may state everything
  through it.

## What it was tested on

- `examples/analysed-subset.jsonld`: the 45 analysed participants are a
  Population of their own, in a sub-context of the study's.
- `examples/scale-extension.jsonld`: the study Context now points to a
  Population and a Setting; four of the five time Contexts lie within it, and
  the fifth, a needs assessment before the study period, does not; each count
  states its unit.

## Still open

- **Where narrowing belongs.** `subContextOf` relates Contexts, and what it
  usually means is that one Population is part of another. Now that
  Population is a class, a `subPopulationOf` between Populations would say
  that directly, and `subContextOf` might not be needed at all. Not added:
  one link is enough to argue about.
- **Population repeats what an Arm is.** An Arm is "a group of units" and a
  Population is "who was studied". Open question 3 in
  [observation-model.md](observation-model.md) is narrowed by this, not
  closed.
- **Narrowing is not checked.** Nothing verifies that a sub-context's
  Population really is part of the broader one.
- **One Population and one Setting per Context.** A study of teachers and
  their pupils needs two Contexts.
- **Per-Arm place and participant mix** in `scale-extension` are still in Arm
  descriptions. Giving each Arm a Context would hold them; the example was
  left as it is to keep this change small.
- **Country** is common to every sector and has a standard code list. It is
  left to the Setting's name, or to a domain vocabulary, for now.
- **`informedBy`** still points an Adjustment at a Context without saying
  which characteristic of it was adjusted for.
