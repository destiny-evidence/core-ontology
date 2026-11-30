# Proposal: describing a Finding

Status: proposed, on branch `proposal/finding-description-and-type` against
the version 2 pre-release. Independent of the hypothesis-tests proposal.

## The problems

1. A Finding could not say what it found. Results reported in words, or
   without a direction, had nowhere to go.
2. Findings over the same Observations could not be told apart.
3. The same design can be written down in more than one way, most visibly a
   difference in differences.

## The design

### Name, description and evidence

`Finding` takes the same provenance properties that `Observation` and
`EffectEstimate` already carry directly:

| Property | Holds |
|----------|-------|
| `name` | A short label |
| `description` | What the comparison found, in the coder's words |
| `supportingText` | The verbatim passage it rests on |
| `sourceLocation` | Where that passage is |
| `codedBy` | Who wrote the description |

`description` is always the coder's wording and `supportingText` is always
verbatim, so no flag is needed to tell them apart. A description with no
supporting text is visibly unsupported.

### Comparison type

`comparisonType` is a coded field on a Finding:

| Concept | Compares | Comparator |
|---------|----------|-----------|
| `betweenGroups` | Different Arms at the same time | The comparator Arm's Observation |
| `changeOverTime` | The same Arm at different times | The earlier Observation |
| `differenceInDifferences` | The change in one Arm against the change in another | The comparator Arm's change-over-time Finding |
| `association` | Measures taken on the same Arm | None |

### Findings that compare Findings

`compares` accepts a Finding as well as an Observation, and
`comparator` names the one compared against. This is for comparisons
whose parts are themselves comparisons: the change in one Arm against the
change in another.

### Shapes

[docs/shapes.md](shapes.md) is a catalogue of the kinds of result we expect,
with one prescribed way to write each.

Two rules keep the direction of every comparison in the record instead of in
a convention:

- A Finding that names a `comparator` compares exactly two things, and reads
  as "the other minus the comparator".
- A difference in differences is always nested: a change-over-time Finding
  for each Arm, and a Finding that compares the two changes.

Considered and not adopted for a difference in differences:

- **One Finding over four Observations.** Fewer Findings, but which pairs are
  subtracted is not stated. A reader has to infer the Arms from the
  comparator and the order in time from free-text time points, and
  `comparator` would mark an Arm and a time at once.
- **One Finding over the two endline Observations.** How a contrast-level
  format such as Cochrane's holds it. The estimate can no longer be followed
  back to the baselines it depends on. A source that gives no more than this
  is written as between groups.
- **Change-score Observations.** Hides that the estimate is a difference of
  changes, and detaches the reported baseline values from it.
- **An endline comparison with a baseline Adjustment.** Apt for a randomised
  trial, wrong for a policy evaluation where the design is the identification
  strategy.

The cost of nesting is Findings with nothing in them. When a paper reports
only the estimates, as Piper et al. (2018) does, every change Finding is
empty: coding all of that paper's results would produce 136 of them. That is accepted for the same reason as
Observations without statistics: the structure is the information.

## What it was tested on

- `examples/did-cluster-trial.jsonld` — one result from Piper et al. (2018),
  a cluster-randomised trial that reports baseline means and estimates but no
  endline means.
- `examples/multi-arm-trial.jsonld` — four arms from the same paper. The
  control's change is written once and shared by the three contrasts.
- `examples/scale-extension.jsonld` — the gain in each round is a
  change-over-time Finding, and the six comparisons between rounds are nested
  differences in differences over them, so their sign is recoverable. The
  ANOVA contrasts have names; the gender result has a description and its
  source sentence.
- `examples/two-arm-trial.jsonld` — the between-groups shape.

The shape check rejected one comparison in the SCALE example on its first
run: women's and men's priorities written as two Observations on one Arm.
They are two Arms here only because nothing else can yet say that two
Observations rest on different people; the population proposal revisits it.

## Not covered

- **Contrasts between groups of arms** and **more than two periods**
  (staggered roll-out, event studies). They have no type and rely on `name`
  and `description`.
- **Exposure versus outcome** in an association.
- **Whether `description` elsewhere** (Arm, Variable, Intervention) should
  also be backed by `supportingText`. Coders have used it for page quotes.
