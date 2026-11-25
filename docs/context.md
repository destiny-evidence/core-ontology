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

| Property | Holds |
|----------|-------|
| `population` | Who or what was studied, in the coder's words |
| `setting` | Where: country, region, type of institution |
| `timePoint` | When, relative to the study (unchanged) |

All are optional free text. Coded characteristics, such as an age band or a
country code, belong to a domain vocabulary, which attaches its own
properties to the same Context.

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
study   population: participants in the study
  ^
  | subContextOf
analysed  population: the 45 participants the correlation was computed on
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

- **Time Contexts stay shareable.** `post-test` is one node used by every
  Arm. It can be a sub-context of the study Context. It cannot be a
  sub-context of one Arm's Context, because it is shared by the others.
- **The catalogue counts time points.** A change-over-time Finding needs two
  distinct `timePoint` values, where it used to need two distinct Context
  nodes. Two Contexts that differ only in population no longer pass as two
  times.
- **A Context may carry only domain properties.** No rule requires one of the
  core properties, because a record coded with a domain vocabulary may state
  everything through it.

## What it was tested on

- `examples/analysed-subset.jsonld`: the 45 analysed participants are a
  sub-context of the study's 87.
- `examples/scale-extension.jsonld`: the study Context now states its
  population and setting; four of the five time Contexts lie within it, and
  the fifth, a needs assessment before the study period, does not; each count
  states its unit.

## Still open

- **An Observation has one Context.** One that needs both a shared time and a
  narrower population needs a Context of its own that lies within both. That
  works, and is clumsy. Separate Population and Setting nodes would remove
  the clumsiness at the cost of two more classes.
- **Narrowing is not checked.** Nothing verifies that a sub-context's
  free-text population really is part of the broader one.
- **Per-Arm place and participant mix** in `scale-extension` are still in Arm
  descriptions. Giving each Arm a Context would hold them; the example was
  left as it is to keep this change small.
- **Country** is common to every sector and has a standard code list. It is
  left to free-text `setting` for now.
- **`informedBy`** still points an Adjustment at a Context without saying
  which characteristic of it was adjusted for.
