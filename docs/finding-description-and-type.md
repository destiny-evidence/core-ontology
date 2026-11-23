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

| Concept | Compares | Comparator |
|---------|----------|-----------|
| `betweenGroups` | Different Arms at the same time | The comparator Arm's Observation |
| `changeOverTime` | The same Arm at different times | The earlier Observation |
| `differenceInDifferences` | The change in one Arm against the change in another | The comparator Arm at the earlier time |
| `association` | Measures taken on the same Arm | None |

### One encoding for a difference in differences

A difference in differences is written as a single Finding that compares four
Observations, two Arms at two times, and names one reference: the reference
Arm at the earlier time. Each of the other three shares an Arm or a Context
with it, so the estimate reads unambiguously as

    (other Arm: later − earlier) − (comparator Arm: later − earlier)

Observations the paper does not report are included without statistics. The
tests enforce this shape on every example typed `differenceInDifferences`.

Considered and not adopted:

- **Nested Findings** (a Finding comparing two change Findings). Self-describing,
  but when a paper reports no within-arm changes every inner Finding is empty.
  On Piper et al. (2018) that would be 136 empty Findings.
- **Change-score Observations.** Hides that the estimate is a difference of
  changes, and detaches the reported baseline values from it.
- **An endline comparison with a baseline Adjustment.** Apt for a randomised
  trial, wrong for a policy evaluation where the design is the identification
  strategy.

## Living with more than one encoding

Other encodings are still valid records; the ontology cannot forbid them. They
are contained in two ways. The comparison type is the same however the
Observations are arranged, so a reader can find every difference in
differences. And there is one documented, tested shape for each type.

## What it was tested on

- `examples/did-cluster-trial.jsonld` — one result from Piper et al. (2018),
  a cluster-randomised trial that reports baseline means and estimates but no
  endline means.
- `examples/scale-extension.jsonld` — the six pairwise comparisons between
  rounds are now typed and their sign is recoverable; the ANOVA contrasts have
  names; the gender result has a description and its source sentence.

## Not covered

- **Contrasts between groups of arms** and **more than two periods**
  (staggered roll-out, event studies). They have no type and rely on `name`
  and `description`.
- **Exposure versus outcome** in an association.
- **Whether `description` elsewhere** (Arm, Outcome, Intervention) should
  also be backed by `supportingText`. Coders have used it for page quotes.
