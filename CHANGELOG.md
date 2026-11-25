# Changelog

Versions follow [semantic versioning](https://semver.org/): a major version
may change what existing records mean, a minor version only adds terms, and a
patch only changes labels, comments or documentation.

## Proposed: Population, Setting and a thinner Context

See `docs/context.md`. Adds terms; withdraws a reading rule that was never
released.

- Added the classes `Population` and `Setting`, each with a `name` and a
  `description`. Domain vocabularies attach coded characteristics to these.
- Added `hasPopulation` on Investigation, Arm and Observation, and
  `subPopulationOf` to link each Population to the broader one it is part of.
  Where two neighbouring levels state a Population, the lower must be the
  same one or part of it.
- Added `hasSetting` on `Context`. A Context now states where and when, not
  who.
- Withdrew the rule that a Context "adds to or replaces" the one above it in
  the record. Contexts are not linked to one another.
- Added `unitOfAnalysis` beside `n` on Investigation, Arm and Observation. The
  check that an Observation counts no more units than its Arm now applies only
  when both count the same unit.
- Change-over-time and difference-in-differences Findings are checked on
  distinct time points, not on distinct Context nodes.

## Proposed: core shapes and a record builder

See `docs/record-builder.md`. Changes no term.

- Added `shapes/evrepo-core-shapes.ttl`: SHACL shapes for every version 2
  class, the comparison-type catalogue from `docs/shapes.md`, and the
  cross-record rules the example tests check. Each property shape also carries
  what a form needs: label, help text, order, group and an editor hint.
- Added `tests/test_shapes.py`: every example conforms, and ten deliberate
  mistakes are rejected.
- Added `form/`, a browser-only prototype that builds its form from the
  shapes, validates as you type and writes JSON-LD.

## Proposed: a clean break from version 1

Version 2 stops carrying version 1 terms. The only version 1 data is a set of
records that can be re-mapped, nothing else depends on them, and version 1
stays published to give those records their meaning. Keeping the old terms
alive was the source of most of the ontology's awkwardness: deprecated classes,
domains widened only for old records, and subclasses that existed only for
compatibility.

- Removed `Condition`, `ControlCondition`, `TemporalCondition`,
  `ObservedResult`, `evaluates`, `comparedTo`, `hasArmData`, `forCondition`,
  `hasOutcome`, `preMean` and `preSd`. `tests/removed-terms.txt` records each
  with its replacement.
- `Intervention` is no longer a kind of `Condition`.
- `hasContext` no longer applies to a `Finding`.
- Nothing is deprecated: a term is either current or removed.
- Added `migration/v1_to_v2.py` and version 1 fixtures; converted records are
  checked against every example rule.
- Replaced the rule "never remove a released term" with "a major version may
  remove terms on the record, and an IRI never changes meaning".

## Proposed: test results

See `docs/test-results.md`. Adds only; nothing existing changes meaning.

- Added `TestResult`, `hasTestResult`, `testType`, `testStatistic`,
  `degreesOfFreedom`, `denominatorDegreesOfFreedom`, `pValue`,
  `pValueComparator`, `referenceValue` and `multiplicityAdjustment`.
- Added the `PValueComparator` enumeration (`equalTo`, `lessThan`,
  `greaterThan`) and a `StatisticalTestScheme` of 14 tests, each matched to a
  STATO or OBI term.
- Widened `name`, `supportingText`, `codedBy` and `sourceLocation` to
  `TestResult`.

## Proposed: describing a Finding

See `docs/finding-description-and-type.md`. Adds only.

- Widened `name`, `description`, `supportingText`, `codedBy` and
  `sourceLocation` to `Finding`.
- Added `comparisonType` and a `ComparisonTypeScheme` of four concepts:
  `betweenGroups`, `changeOverTime`, `differenceInDifferences`, `association`.
- Widened the range of `compares` to Observation or Finding, and added
  `referenceFinding`, so a Finding can compare Findings.
- Added `docs/shapes.md`, a catalogue of prescribed shapes, checked by the
  tests for every typed Finding.

## Proposed: populations and dropout

See `docs/population-and-dropout.md`. Adds only.

- Widened `hasContext` to Investigation and Arm, so a population and setting
  can be stated once and refined lower down.
- Widened `n` to Investigation and Arm. Dropout is the difference between an
  Arm's count and an Observation's.

## 2.0.0-alpha.1 (pre-release)

Adds the Observation-centred model. See `docs/observation-model.md`.

- Added `Arm`, `Observation`, `Adjustment`, `hasArm`, `hasObservation`,
  `hasIntervention`, `compares`, `referenceObservation`, `hasAdjustment`,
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
