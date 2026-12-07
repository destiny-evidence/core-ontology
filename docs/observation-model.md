# Version 2: the Observation-centred model

Status: pre-release (`2.0.0-alpha.1`). Proposed at the DESTINY Open Data Format
Hackathon. Not ready to release: see [Open questions](#open-questions).

## The model

Version 1 is built around the Finding: one comparison, on one outcome. Version
2 makes the Observation the unit of data and makes Arms first-class.

```mermaid
erDiagram
    INVESTIGATION ||--|{ ARM : "hasArm"
    INVESTIGATION ||--o{ FINDING : "hasFinding"
    ARM ||--o{ INTERVENTION : "hasIntervention"
    ARM ||--o{ EXPOSURE : "hasExposure"
    ARM ||--|{ OBSERVATION : "hasObservation"
    OBSERVATION }o--o| TIME_POINT : "hasTimePoint"
    OBSERVATION }o--o| SETTING : "hasSetting"
    OBSERVATION }o--o| VARIABLE : "measures"
    FINDING }o--|{ OBSERVATION : "compares"
    FINDING ||--o{ EFFECT_ESTIMATE : "hasEffectEstimate"
    EFFECT_ESTIMATE ||--o{ ADJUSTMENT : "hasAdjustment"
```

| Class | Definition | Example |
|-------|------------|---------|
| Investigation | Research reported in a reference | A journal article |
| Arm | A group of units (people, places…) in a study | Control, intervention |
| Observation | A single measurement on an arm, or a result about the study as a whole | Blood pressure |
| TimePoint | When an observation was made | Post-test at 6 weeks |
| Setting | Where: stated for the study, an arm or an observation | Rural primary schools, Kenya |
| Finding | A comparison of two or more observations | Drug vs placebo |
| EffectEstimate | The quantified comparison | Risk ratio 0.8 |
| Adjustment | A characteristic an effect estimate was adjusted for | Age |

A Finding's observations may come from different Arms (treatment vs control)
or the same Arm (pre vs post).

**A Finding is a comparison, not any result.** It always compares at least two
Observations. "Prevalence was 12%" is a finding in the everyday sense but has
no `Finding` here: it is an Observation on its own. To list what a study
found, read its Observations as well as its Findings.

## Why

| Weakness in version 1 | Version 2 |
|-----------------------|-----------|
| Time was squeezed in as a kind of Condition | Time is a TimePoint on the Observation |
| Everything had to be "A against B" | Observations stand alone; a Finding is only needed for a comparison |
| Nowhere to say what an estimate was adjusted for | Adjustment is explicit |
| Arm results were per finding, so the same arm could be described inconsistently | Arms are described once |
| Prevalence studies had no Finding to hang data on | No Finding required |
| Arm data duplicated under each Finding | Findings refer to shared Observations |
| Qualitative data had nowhere to live | Representable as Observations |

## Changes from version 1

Version 2 is a clean break. The terms it replaces are removed, not
deprecated, and a version 1 record is not a valid version 2 record.

Version 1 remains published. A record written for version 1 keeps its meaning
by being read against the version 1 release, which its context already names.
A removed term's IRI is never defined again, so it cannot come to mean
something else; `tests/removed-terms.txt` is the list and the tests enforce it.

| Version 1 | Version 2 |
|-----------|-----------|
| `ObservedResult` | `Observation`, held by an Arm |
| `hasArmData`, `forCondition` | `hasArm`, `hasObservation`; a Finding refers to Observations with `compares` |
| `Condition`, `ControlCondition` | `Arm`. A control is an Arm with no Intervention, or with the comparator as its Intervention. |
| `TemporalCondition` | A `TimePoint` on the Observation; one Arm observed more than once |
| `evaluates`, `comparedTo` | `compares`, `comparator` |
| `hasOutcome` on a Finding | `measures` on each Observation |
| `Context`, `hasContext` on a Finding | Removed. When is `hasTimePoint` on each Observation; where is `hasSetting` on the study, Arm or Observation |
| `preMean`, `preSd` | A baseline Observation of its own |
| `Intervention`, a kind of Condition | `Intervention`, on its own, attached to an Arm with `hasIntervention` |

Unchanged: `LinkedDataEnhancement`, `Investigation`, `hasInvestigation`,
`hasFinding`, `Finding`, `Outcome`, `EffectEstimate` and its
properties, the summary statistics, the CodingAnnotation pattern, and the
effect-size-metric and estimate-source schemes.

### Migrating records

`migration/v1_to_v2.py` rewrites a version 1 record in the version 2 shape. It
is a starting point for re-mapping existing records, not a finished tool:

- Each condition becomes an Arm, and each result an Observation on it.
- Two time points compared become one Arm observed twice.
- A baseline carried as `preMean` becomes an Observation of its own.
- A Finding's Context is dropped if it is empty. If it holds anything the
  conversion stops: whether those properties describe a Population or a
  Setting is for the vocabulary that defined them.
- Domain properties that version 1 put on a Finding are passed through
  unchanged. Re-homing them is for the domain vocabulary.

The tests convert the version 1 fixtures in `migration/` and run every example
check on the result.

## Additions beyond the hackathon notes

The notes define the entities and relationships but not everything needed to
write a record. These were added and need confirming:

- **`Variable`, and `measures` on Observation.** The hackathon diagram has no
  entity for what an Observation measured. `Variable` is the neutral class:
  an outcome, an exposure, a predictor. It is the specific measure a study
  used, not the shared concept: two studies with different literacy tests
  have two Variables, and `sharedConcept` links each to the same concept in a
  domain vocabulary. That link is where results are joined across studies
  (see [shared-concept.md](shared-concept.md)). `Outcome` is kept as a kind of
  Variable, for domain vocabularies that code outcomes. `hasOutcome` was not
  reused: "an Observation has an outcome" reads wrongly.
- **`Characteristic`.** A second kind of Variable, for what describes who
  was studied and is not an outcome. See
  [characteristics.md](characteristics.md).
- **`concerns`.** The general link from an Observation or a Finding to a
  Variable. `measures` is a sub-property of it, for measurements; a
  qualitative Observation uses `concerns` directly. A Finding may use it to
  say which Variables it is about, limited to those its Observations measure
  or concern. A reader that does not apply sub-property reasoning has to ask
  for both properties.
- **`Intervention` and `hasIntervention` on Arm.** The worked examples label
  arms by intervention; the diagram has no entity for it.
- **`Exposure`, and `StudyFactor` above it and `Intervention`.** For Arms
  set apart by something nobody applied, as in a cohort study. See
  [study-factors.md](study-factors.md).
- **`comparator`.** "Compares two or more observations" loses the
  direction version 1 had, and without it the sign of an effect is undefined.
- **`hasFinding` stays on Investigation.** Otherwise a Finding has no home in a
  nested document.
- **A time point for each Observation,** for what `TemporalCondition` held.
  First a free-text `timePoint` on a Context, now a `TimePoint` class.
- **`name` and `description`** on Arm, Observation and Adjustment.

## Open questions

From the hackathon model itself:

1. **Pre/post has two allowed shapes** (two Arms, or one Arm observed twice).
   Two encodings of one design will not be comparable.
2. **Context is one per Observation and includes time**, so population and
   setting repeat for every time point. Addressed by removing Context: see
   [docs/setting.md](setting.md).
3. **Population appears twice**: in the Arm ("a group of units") and in the
   Context.
4. **`baselineAdjusted` and `clusteringAdjusted` overlap with `Adjustment`.**
5. **Adjustment → Context** says where a characteristic comes from, not its
   value. `informedBy` is removed with Context.

Found by mapping real records (`examples/scale-extension.jsonld` marks each
with a `_gap` note):

6. **Findings reported without group-level data.** Papers often give only
   the comparison (a test result, an odds ratio). Handled with *sparse
   Observations*: an Observation that says which Arm and Outcome were
   measured, at which TimePoint, and carries no statistics. Every statistic is
   already optional, so this needs no new terms. Still to decide: how a reader
   tells "not reported by the paper" from "not extracted". Proposed: allow
   `status` (`notReported`) on an Observation.
7. **Findings over the same Observations are indistinguishable.** Addressed
   by the proposal in
   [docs/finding-description-and-type.md](finding-description-and-type.md):
   `name`, `description` and `comparisonType` on Finding.
8. **One `comparator` is not enough** for a comparison of changes.
   Addressed for a difference in differences by the same proposal. Contrasts
   between groups of arms, and designs with more than two periods, remain
   open.
9. **No test statistics.** Addressed by the hypothesis-tests proposal: see
   [docs/hypothesis-tests.md](hypothesis-tests.md).
10. **Observation has no generic value or unit.** A percentage reported
    without a denominator fits neither `mean` nor `events`/`n`.
11. **No unit of analysis.** `n` may count people, clusters or something else.
    Addressed by the proposal in [docs/unit-of-analysis.md](unit-of-analysis.md).
12. **Core Context holds only `timePoint`.** Without a domain vocabulary,
    country, population and subgroup fall into free text. Addressed by the
    proposals in [docs/setting.md](setting.md), which also removes Context,
    and [docs/population.md](population.md).
13. **Arms cannot be composed**, so pooled results need an unrelated Arm.
    Addressed for results pooled across a whole study by the proposal in
    [docs/study-level-observations.md](study-level-observations.md).
14. **`EffectSizeMetricScheme` is short**: no normalized gain or
    variance-explained measures. Candidate source and mapping target: STATO.
15. **System-level results** (a policy adopted) are not measurements on a
    group of units. Addressed by the same proposal: they belong to the
    Investigation.

16. **One-sample comparisons.** Addressed by the hypothesis-tests proposal: a
    Finding compares the Observation with a `Benchmark` that holds the fixed
    value and says where it came from.
17. **The name `Finding`.** It invites recording one for every result.
    `Comparison` would be clearer. With a clean break a rename is possible,
    at the cost of also renaming `hasFinding`. Kept for now.

18. **More than one valid encoding.** The same design can still be written
    in more than one way. Contained by [docs/shapes.md](shapes.md), which
    prescribes one shape per kind of result and checks typed Findings.
