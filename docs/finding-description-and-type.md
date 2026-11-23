# Proposal: describing a Finding

Status: proposed, on branch `proposal/finding-description-and-type` against
the version 2 pre-release. Independent of the test-results proposal.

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

| Concept | Compares | Reference |
|---------|----------|-----------|
| `betweenGroups` | Different Arms at the same time | The reference Arm's Observation |
| `changeOverTime` | The same Arm at different times | The earlier Observation |
| `differenceInDifferences` | The change in one Arm against the change in another | The reference Arm at the reference time |
| `association` | Measures taken on the same Arm | None |

### Findings that compare Findings

`compares` accepts a Finding as well as an Observation, and
`referenceFinding` names the one compared against. This is for comparisons
whose parts are themselves comparisons: the change in one Arm against the
change in another.

### Shapes

[docs/shapes.md](shapes.md) is a catalogue of the kinds of result we expect,
with one prescribed way to write each. A difference in differences has two:
nested where the paper reports each Arm's change, flat where it reports only
the estimate.

Considered and not adopted for a difference in differences:

- **Nesting always.** When a paper reports no within-arm changes every inner
  Finding is empty. On Piper et al. (2018) that would be 136 empty Findings.
- **Flat always.** Discards the within-arm changes when a paper does report
  them, and cannot express anything deeper than two by two.
- **Change-score Observations.** Hides that the estimate is a difference of
  changes, and detaches the reported baseline values from it.
- **An endline comparison with a baseline Adjustment.** Apt for a randomised
  trial, wrong for a policy evaluation where the design is the identification
  strategy.

## Living with more than one encoding

Other encodings are still valid records; the ontology cannot forbid them. They
are contained in two ways. The comparison type is the same however the
Observations are arranged, so a reader can find every difference in
differences. And the shapes catalogue prescribes how each kind of result is
written, with a check for every typed Finding.

## What it was tested on

- `examples/did-cluster-trial.jsonld` — one result from Piper et al. (2018),
  a cluster-randomised trial that reports baseline means and estimates but no
  endline means.
- `examples/scale-extension.jsonld` — the gain in each round is a
  change-over-time Finding, and the six comparisons between rounds are nested
  differences in differences over them, so their sign is recoverable. The
  ANOVA contrasts have names; the gender result has a description and its
  source sentence.
- `examples/two-arm-trial.jsonld` — the between-groups shape.

The shape check found an error in the SCALE example on its first run: a
comparison of women's and men's priorities had been written as two
Observations on one Arm.

## Not covered

- **Contrasts between groups of arms** and **more than two periods**
  (staggered roll-out, event studies). They have no type and rely on `name`
  and `description`.
- **Exposure versus outcome** in an association.
- **Whether `description` elsewhere** (Arm, Variable, Intervention) should
  also be backed by `supportingText`. Coders have used it for page quotes.
