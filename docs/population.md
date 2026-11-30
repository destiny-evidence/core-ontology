# Proposal: Population

Status: proposed, on branch `proposal/population`. Builds on
[setting.md](setting.md). **The design is not settled**: see "Decisions to
make" before reviewing the detail.

## The problem

Nothing in the core says who was studied. Nothing says either how the people
a measurement rests on relate to the Arm they were drawn from, beyond the two
counts.

## The design

**Who was studied is a `Population`,** a class with a `name` and a
`description`. Domain vocabularies attach coded characteristics that define
membership, such as an age band, to it.

**It follows the structure of the study.**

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
   hasArm                               | the same Population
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

**A subgroup is an Observation's Population, not an Arm.** An Arm is a group
the design creates: by allocation, by exposure, or by recruiting it
separately. Girls and boys within a treatment group were not allocated
separately and receive the same Intervention, so they are two Populations
within one Arm. [shapes.md](shapes.md) used to make any compared subgroup an
Arm, because nothing else could say that two Observations rest on different
people. Subgroup effects in a two-arm trial then needed four Arms, each
repeating the Intervention, with nothing to say which were parts of which.

The shapes are therefore defined by group, not by Arm. An Observation's group
is its own Population where it states one, otherwise its Arm. A
between-groups Finding compares Observations of different groups; a change
over time or an association stays within one.

**An Adjustment can point at a Population** with `informedBy`. Papers often
say only that an estimate was "adjusted for population" or for differences
between groups. That is opaque, but it is what is reported, and pointing at
the Population records whose make-up was accounted for without guessing
which characteristics were used. `informedBy` used to point at a Context,
which the setting proposal removed.

## Why Population is not tied to time

An earlier draft put `hasPopulation` on Context, which then held the time of
an Observation, and linked Contexts with a `subContextOf`. Two things were
wrong with it, and they are why a Population is stated on the Arm and not
alongside the time.

- **Time is shared across Arms and population is not.** `post-test` is one
  time point used by every Arm in a trial. It could not also name one Arm's
  Population, so a coder had to choose between sharing the time and stating
  who.
- **There would be two ways to say the same thing.** An Arm's population
  could be written directly or through the time its Observations share.
  [shapes.md](shapes.md) exists to stop that.

What `subContextOf` was used for was always a statement about people: these
45 are among those 87. `subPopulationOf` says that directly.

## What it was tested on

- `examples/analysed-subset.jsonld`: the study and its single Arm share one
  Population; the two Observations point at a sub-population of 45.
- `examples/scale-extension.jsonld`: the study states a Population. Women and
  men farmers in the two diagnostic samples, which had been Arms, are
  Populations on Observations of one Arm each. So are the extension agents
  and farmers that one Arm's Observations rest on.
- The subgroups snippet in [shapes.md](shapes.md): girls against boys within
  one Arm.
- Four deliberate mistakes are rejected: a between-groups Finding whose
  Observations share an Arm and a Population, a Population that is part of
  itself, an Arm's Population unconnected to the study's, and an
  Observation's unconnected to its Arm's.

## Decisions to make

- **Can an Arm involve more than one Population?** In
  `examples/did-cluster-trial.jsonld` the intervention is professional
  development for teachers and the outcome is pupils' letter fluency.
  Teachers are not a sub-population of pupils, or the reverse. A trial that
  reports a teacher-level and a pupil-level outcome for the same Arm would
  fail the chain check as written, because an Arm takes one Population. The
  smallest fix: let an Arm point at several, and require an Observation's
  Population to be within one of them.
- **When does an Observation state its own Population?** Proposed: when it
  rests on a subgroup or an analysed subset of its Arm. Where units are lost between time points, the counts are all that
  records it.
- **Should Population carry a count?** The three `n` values are the sizes of
  the three Populations. Proposed: no. `n` stays beside the mean and standard
  deviation it qualifies on an Observation, as [counts.md](counts.md) argues,
  and a
  Population with no count has nothing to disagree with.
- **Whether a school is a setting or a unit depends on the study.** For pupil
  test scores it is a Setting. For a school-level outcome the schools are the
  Population and the district is the Setting.

## Still open

- **The same subgroup in two Arms is two Populations.** Girls in the treatment
  Arm and girls in the control Arm share a name and nothing else, until a
  domain vocabulary or the characteristics proposal codes what defines them.
- **Arm or subgroup is a judgement at the edge.** A study whose whole purpose
  is to compare boys with girls could be read either way. The rule here is
  one Arm, because nothing was done differently to them.
- **An Arm and its Population say nearly the same thing.** An Arm is "a group
  of units". The Arm holds the Intervention and the Observations; the
  Population describes who is in it. Open question 3 in
  [observation-model.md](observation-model.md) is narrowed, not closed.
- **An Observation with no Population is read as resting on its Arm's.** That
  is what "a measurement on an Arm" means, and it is reached by a link, but
  it is still something a reader has to know.
- **The chain can be left half-built.** If an Observation states a Population
  and its Arm does not, nothing connects it to anything and no check fires.
- **Pooled Arms.** A pooled Arm's Population is the union of other Arms'.
  `subPopulationOf` can point the parts at the whole; nothing says the whole
  is exactly those parts.
- **Narrowing is checked by link, not by meaning.**
- **An Adjustment for a named characteristic** such as age would be better
  pointed at the Variable for it. `informedBy` says whose make-up, not which
  characteristic.
