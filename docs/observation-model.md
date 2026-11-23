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
    ARM ||--|{ OBSERVATION : "hasObservation"
    OBSERVATION ||--|| CONTEXT : "hasContext"
    OBSERVATION }o--o| VARIABLE : "measures"
    FINDING }o--|{ OBSERVATION : "compares"
    FINDING ||--o{ EFFECT_ESTIMATE : "hasEffectEstimate"
    EFFECT_ESTIMATE ||--o{ ADJUSTMENT : "hasAdjustment"
    ADJUSTMENT }o--o| CONTEXT : "informedBy"
```

| Class | Definition | Example |
|-------|------------|---------|
| Investigation | Research reported in a reference | A journal article |
| Arm | A group of units (people, places…) in a study | Control, intervention |
| Observation | A single measurement on an arm | Blood pressure |
| Context | Population, setting and time of an observation | 400 adults, UK, post-test at 6 weeks |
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
| Time was squeezed in as a kind of Condition | Time is part of an Observation's Context |
| Everything had to be "A against B" | Observations stand alone; a Finding is only needed for a comparison |
| Nowhere to say what an estimate was adjusted for | Adjustment is explicit |
| Arm results were per finding, so the same arm could be described inconsistently | Arms are described once |
| Prevalence studies had no Finding to hang data on | No Finding required |
| Arm data duplicated under each Finding | Findings refer to shared Observations |
| Qualitative data had nowhere to live | Representable as Observations |

## Compatibility with version 1

Version 2 adds to version 1 and removes nothing. A version 1 record is a valid
version 2 record; `examples/v1-two-arm-trial.jsonld` is checked on every change
to keep that true.

| Version 1 term | In version 2 |
|----------------|--------------|
| `ObservedResult` | Deprecated. Now a subclass of `Observation`, so the statistics properties still apply. |
| `hasArmData`, `forCondition` | Deprecated. Use `hasArm`, `hasObservation` and `compares`. |
| `Condition`, `ControlCondition` | Deprecated. The group is an `Arm`. |
| `TemporalCondition` | Deprecated. Use `timePoint` on the Context. |
| `Intervention` | Kept, still a subclass of `Condition`. Attached to an Arm with `hasIntervention`. |
| `evaluates` | Deprecated. Use `compares`. |
| `comparedTo` | Deprecated, meaning unchanged. Use `referenceObservation`. |
| `hasContext` | Domain widened from Finding to Finding or Observation. |
| `hasOutcome` | Deprecated, domain unchanged. An Observation says what it measured with `measures`. |
| `preMean`, `preSd` | Deprecated. A baseline is its own Observation. |
| `n`, `mean`, `sd` and the other statistics | Domain is now `Observation`. |
| `derivedFrom` | Range is now `Observation`. |

Validators that do not apply subclass reasoning will not see that an
`ObservedResult` is an `Observation`. The SHACL shapes will need to allow for
that when they move here.

## Additions beyond the hackathon notes

The notes define the entities and relationships but not everything needed to
write a record. These were added and need confirming:

- **`Variable`, and `measures` on Observation.** The hackathon diagram has no
  entity for what an Observation measured. `Variable` is the neutral class:
  an outcome, an exposure, a predictor. It is the specific measure a study
  used, not the shared concept: two studies with different literacy tests
  have two Variables, and a domain vocabulary links each to the same concept.
  That link is where results are joined across studies. `Outcome` is kept as a kind of
  Variable, so version 1 records and domain vocabularies built on it remain
  valid. `hasOutcome` was not reused: "an Observation has an outcome" reads
  wrongly, and stretching a version 1 property over a second class left it
  unclear whether a version 2 Finding should carry one.
- **`concerns`.** The general link from an Observation or a Finding to a
  Variable. `measures` is a sub-property of it, for measurements; a
  qualitative Observation uses `concerns` directly. A Finding may use it to
  say which Variables it is about, limited to those its Observations measure
  or concern. A reader that does not apply sub-property reasoning has to ask
  for both properties.
- **`Intervention` and `hasIntervention` on Arm.** The worked examples label
  arms by intervention; the diagram has no entity for it.
- **`referenceObservation`.** "Compares two or more observations" loses the
  direction version 1 had, and without it the sign of an effect is undefined.
- **`hasFinding` stays on Investigation.** Otherwise a Finding has no home in a
  nested document.
- **`timePoint` on Context.** A free-text placeholder for what
  `TemporalCondition` held.
- **`name` and `description`** on Arm, Observation and Adjustment.

## Open questions

From the hackathon model itself:

1. **Pre/post has two allowed shapes** (two Arms, or one Arm observed twice).
   Two encodings of one design will not be comparable.
2. **Context is one per Observation and includes time**, so population and
   setting repeat for every time point. Addressed by the proposal in
   [docs/population-and-dropout.md](population-and-dropout.md).
3. **Population appears twice**: in the Arm ("a group of units") and in the
   Context. Addressed by the same proposal.
4. **`baselineAdjusted` and `clusteringAdjusted` overlap with `Adjustment`.**
5. **Adjustment → Context** says where a characteristic comes from, not its
   value.

Found by mapping real records (`examples/scale-extension.jsonld` marks each
with a `_gap` note):

6. **Findings reported without group-level data.** Papers often give only
   the comparison (a test result, an odds ratio). Handled with *sparse
   Observations*: an Observation that says which Arm and Outcome were
   measured, in which Context, and carries no statistics. Every statistic is
   already optional, so this needs no new terms. Still to decide: how a reader
   tells "not reported by the paper" from "not extracted". Proposed: allow
   `status` (`notReported`) on an Observation.
7. **Findings over the same Observations are indistinguishable.** Finding and
   EffectEstimate have no `name` or `description`, and `compares` carries no
   roles. An omnibus test and its contrasts look identical.
8. **One `referenceObservation` is not enough** for a comparison of changes,
   such as a difference in differences.
9. **No test statistics.** t, F, degrees of freedom and p-value have no
   property. Proposed: a `TestResult` class on Finding or EffectEstimate.
10. **Observation has no generic value or unit.** A percentage reported
    without a denominator fits neither `mean` nor `events`/`n`.
11. **No unit of analysis.** `n` may count people, clusters or something else.
12. **Core Context holds only `timePoint`.** Without a domain vocabulary,
    country, population and subgroup fall into free text.
13. **Arms cannot be composed**, so pooled results need an unrelated Arm.
14. **`EffectSizeMetricScheme` is short**: no normalized gain or
    variance-explained measures. Candidate source and mapping target: STATO.
15. **System-level results** (a policy adopted) are not measurements on a
    group of units.

16. **One-sample comparisons.** A test of one Observation against a fixed
    value (a prevalence against a benchmark, a mean change against zero) is a
    comparison with a single Observation. To be handled as an explicit
    exception when `TestResult` is designed, which needs somewhere to hold the
    reference value.
17. **The name `Finding`.** It invites recording one for every result.
    `Comparison` would be clearer, but `Finding` is a released term, so a
    rename means deprecating it along with `hasFinding`. Kept for now.

Questions 7 and 8 are structural and should be settled before release.

## Examples

- `examples/scale-extension.jsonld` — Ozor et al. (2026),
  doi:10.3390/su18178996. Mixed methods, uncontrolled pre/post over four
  rounds, mapped with core terms only. Generated by
  `examples/build_scale_example.py`.
- `examples/v1-two-arm-trial.jsonld` — a version 1 record, for compatibility.
