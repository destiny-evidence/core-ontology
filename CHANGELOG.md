# Changelog

Versions follow [semantic versioning](https://semver.org/): a major version
may change what existing records mean, a minor version only adds terms, and a
patch only changes labels, comments or documentation.

## Proposed: hypothesis tests

See `docs/hypothesis-tests.md`. Adds only; nothing existing changes meaning.

- Added `HypothesisTest`, `hasHypothesisTest`, `testStatistic`,
  `degreesOfFreedom`, `denominatorDegreesOfFreedom`, `pValue`,
  `pValueComparator` and `multiplicityAdjustment`.
- Added `Benchmark` and `comparatorValue`: a fixed value the study did not
  measure, which a Finding compares one Observation with. Widened `compares`,
  `comparator`, `name`, `description` and the provenance properties to it.
- Added the `PValueComparator` enumeration (`equalTo`, `lessThan`,
  `greaterThan`).
- Added 16 subclasses of `HypothesisTest`, so the test used is the node's
  type. Four group tests by the statistic they report (`TTest`, `FTest`,
  `ChiSquaredTest`, `ZTest`); the rest are specific tests. Each points to a
  STATO or OBI term.
- Widened `name`, `supportingText`, `codedBy` and `sourceLocation` to
  `HypothesisTest`.

## Proposed: describing a Finding

See `docs/finding-description-and-type.md`. Adds only.

- Widened `name`, `description`, `supportingText`, `codedBy` and
  `sourceLocation` to `Finding`.
- Added `comparisonType` and a `ComparisonTypeScheme` of four concepts:
  `betweenGroups`, `changeOverTime`, `differenceInDifferences`, `association`.
- Widened the range of `compares` to Observation or Finding, and added
  `comparator`, so a Finding can compare Findings.
- A Finding that names a `comparator` compares exactly two things. A
  difference in differences always compares two change-over-time Findings.
- Added a figure and a JSON-LD snippet for each shape, in `docs/shapes.md`.
- Added `docs/shapes.md`, a catalogue of prescribed shapes, checked by the
  tests for every typed Finding.

## Proposed: counts at study, Arm and Observation level

See `docs/counts.md`. Adds only.

- Widened `n` to Investigation and Arm, so a paper's counts can be recorded at
  the level it reports them.

## 2.0.0-alpha.1 (pre-release)

Adds the Observation-centred model. See `docs/observation-model.md`.

- Added `Arm`, `Observation`, `Adjustment`, `hasArm`, `hasObservation`,
  `hasIntervention`, `compares`, `comparator`, `hasAdjustment`,
  `informedBy` and `timePoint`.
- Deprecated `ObservedResult`, `Condition`, `ControlCondition`,
  `TemporalCondition`, `evaluates`, `comparedTo`, `hasArmData`, `forCondition`,
  `preMean` and `preSd`. None are removed.
- Widened `hasContext` to Finding or Observation, and `name` and
  `description` to Arm, Observation and Adjustment.
- Added `Variable`, the neutral class for anything measured, with `Outcome`
  as a kind of it.
- Added `concerns` (Observation or Finding → Variable) and its sub-property
  `measures` (Observation → Variable). Deprecated `hasOutcome`, whose domain
  stays as version 1 had it; it is also a sub-property of `concerns`.
- Moved the summary statistics from `ObservedResult` to `Observation`.
  `ObservedResult` is now a subclass of `Observation`, so they still apply.

Numbered as a major version because `Finding` and `Context` are described more
broadly than before, although version 1 records remain valid.

## 1.0.0

The core vocabulary as it stood in
[taxonomy-builder](https://github.com/destiny-evidence/taxonomy-builder)
(`vocab/evrepo-core/evrepo-core.ttl`) when it moved to this repository.

- Added `owl:versionInfo`.
- Defined `evrepo:allowMultiple`, which the ontology used but never declared.
