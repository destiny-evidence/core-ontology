# Changelog

Versions follow [semantic versioning](https://semver.org/): a major version
may change what existing records mean, a minor version only adds terms, and a
patch only changes labels, comments or documentation.

## Proposed: The link to a shared concept

See `docs/shared-concept.md`. Adds one term.

- Added `sharedConcept`, linking a study's own Variable, Intervention or
  Exposure to the concept a review's or a community's vocabulary shares
  across studies.

## Proposed: Which way a Variable runs

See `docs/desirable-direction.md`. Adds one property and three values.

- Added `desirableDirection` on a Variable, with the values `higherIsBetter`,
  `lowerIsBetter` and `neitherIsBetter`. It describes the measure, not a
  result.

## Proposed: The unit a Variable is measured in

See `docs/measurement-unit.md`. Adds one term.

- Added `measurementUnit` on a Variable: the unit this study recorded it in,
  as text.

## Proposed: Kinds of Observation

See `docs/observation-kinds.md`. Changes how existing Observations are typed.

- Added `DichotomousObservation` and `ContinuousObservation`, subclasses of
  Observation. The kind of measure decides which numbers one may hold.
- `events` now belongs to a DichotomousObservation; `mean`, `sd` and `se` to a
  ContinuousObservation. An Observation that states them must state its kind.
- Added `percentage`, and `median`, `lowerQuartile`, `upperQuartile`,
  `minimum` and `maximum`.
- Widened `confidenceLevel` to an Observation, which could already hold an
  interval but not its level.

## Proposed: Study factors, and Exposure beside Intervention

See `docs/study-factors.md`. Adds four terms and gives one a parent.
Existing records keep their meaning.

- Added `Exposure`, for something an Arm's units were exposed to that nobody
  applied: a flood, a heatwave, air pollution. It attaches to an Arm with
  `hasExposure`.
- Added `StudyFactor`, the parent of `Intervention` and `Exposure`: what sets
  an Arm apart and what the study asks the effect of. It is abstract; the
  shapes reject a bare `StudyFactor` and a node that is both kinds.
- Added `hasStudyFactor`. `hasIntervention` and `hasExposure` are its
  sub-properties, so a reader can ask for either with one property.
- `Intervention` is now a kind of `StudyFactor`, and its comment no longer
  says it covers exposures.
- The Arm shape offers Exposures beside Interventions.

## Proposed: A name and description on any node

Widens two terms.

- Removed the domain of `name` and `description`, so any node may carry
  them. There is no longer a list of classes to keep up to date.
- The Investigation shape offers a name, a short label such as the first
  author and year, and a description.

## Proposed: provenance property improvements

Widens two terms and removes one.

- Removed the domain of `supportingText`, so any node can carry the passage
  from the source that supports it.
- Removed the domain of `sourceLocation`, so any node can say where in the
  source it was found.
- The shapes offer both on every kind of node but `LinkedDataEnhancement`, so
  a form has a place for them on a study, an Arm or a Population too. A
  CodingAnnotation has a shape for its provenance fields; its value and
  status are still not shaped.
- Removed `codedBy`, recorded in `tests/removed-terms.txt`.
  `migration/v1_to_v2.py` drops it from converted records.

## Proposed: Observations that belong to the study

See `docs/study-level-observations.md`. Widens one term.

- Widened `hasObservation` to an Investigation as well as an Arm, for a
  result about the study as a whole: figures pooled across its Arms, a
  whole-sample baseline, or a result about no group of units.
- The shapes read an Observation's group as its Population, otherwise its
  Arm, otherwise the study.
- An Observation belongs to one Arm or to the study, never to two. One on
  the study that rests on a single Arm's Population is rejected.
- An Arm no longer needs an Observation.

## Proposed: Characteristics

See `docs/characteristics.md`. Adds one term.

- Added `Characteristic`, a kind of `Variable` for what describes who was
  studied and is not an outcome of the study. It is disjoint with `Outcome`.

## Proposed: Population

See `docs/population.md`. Adds terms. The design is not settled.

- Added the class `Population`, with a `name` and a `description`. Domain
  vocabularies attach coded characteristics to it.
- Added `hasPopulation` on Investigation, Arm and Observation, and
  `subPopulationOf` to link each Population to the broader one it is part of.
- A subgroup is a Population on its Observations, not an Arm. The shapes
  compare groups: a Population where an Observation states one, otherwise its
  Arm.
- An Arm's Population must be the study's or part of it, where both are
  stated. An Observation's Population is whoever was measured and need not
  be part of its Arm's; it may not be a group of a different Arm.
- The definitions of between-groups and difference-in-differences comparisons
  speak of groups, not Arms.
- Added `informedBy`, pointing an Adjustment at the Population whose make-up
  it accounts for.

## Proposed: TimePoint and Setting, in place of Context

See `docs/setting.md`. Removes terms.

- Removed `Context` and `hasContext`, both recorded in
  `tests/removed-terms.txt`, and the pre-release terms `timePoint` and
  `informedBy`.
- Added the class `TimePoint`, with a `name` and a `description`, and
  `hasTimePoint` to point an Observation at one.
- Added `follows`, from a TimePoint to the latest one it is known to come
  after. A TimePoint follows at most one other; several may follow the same
  one where the paper does not order them.
- A between-groups Finding compares Observations at one TimePoint, and a
  difference in differences compares two changes over the same two
  TimePoints, starting from the same one.
- Added the class `Setting`, with a `name` and a `description`, and
  `hasSetting` on an Investigation, an Arm or an Observation. Domain
  vocabularies attach coded characteristics, such as country, to it.
  There may be several at any level, as in a multi-centre trial.
- `migration/v1_to_v2.py` stops on a version 1 Context that holds anything.

## Proposed: unit of analysis

See `docs/unit-of-analysis.md`. Adds one term.

- Added `unitOfAnalysis` beside `n` on Investigation, Arm and Observation.
- The check that an Observation counts no more units than its Arm now applies
  only when both state the same unit, or neither states one.

## Proposed: core shapes

See `docs/core-shapes.md`. Changes no term.

- Added `shapes/evrepo-core-shapes.ttl`: SHACL shapes for every version 2
  class, the comparison-type catalogue from `docs/shapes.md`, and the
  cross-record rules the example tests check. Each property shape also carries
  what a form needs: label, help text, order, group and an editor hint.
- Added `tests/test_shapes.py`: every example conforms, and seventeen
  deliberate mistakes are rejected.
- Change-over-time and difference-in-differences Findings are checked on
  distinct time points, not on distinct Context nodes, in the shapes and in
  `tests/test_examples.py`.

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
