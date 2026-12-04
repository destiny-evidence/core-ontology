# Proposal: hypothesis tests

Status: proposed, on branch `proposal/test-result` against the version 2
pre-release.

## The problem

Papers report hypothesis tests (t, F, p) alongside or instead of effect
estimates. The core had nowhere to put them. That loses two things a synthesis
needs: the means to back-compute a standard error or effect size when a paper
gives only a test, and any result that is reported as a test and nothing else.

## The design

A `HypothesisTest` records one reported test. It hangs off the
`EffectEstimate` it tests, or off the `Finding` when the paper gives no
estimate.

| Term | Holds |
|------|-------|
| `hasHypothesisTest` | Finding or EffectEstimate → HypothesisTest, any number |
| the node's type | Which test: a subclass of `HypothesisTest` |
| `name` | The test's name when it has no class here |
| `testStatistic` | The t, F, z, chi-squared or W value |
| `degreesOfFreedom` | Degrees of freedom; the numerator for an F-test |
| `denominatorDegreesOfFreedom` | For an F-test only |
| `pValue` | The number reported |
| `pValueComparator` | `lessThan` or `greaterThan` when the paper gives a bound; absent means exact |
| `multiplicityAdjustment` | Holm, Bonferroni, Tukey HSD… as free text |

```json
{ "@type": "EffectEstimate", "pointEstimate": 53.8,
  "confidenceIntervalLower": 51.4, "confidenceIntervalUpper": 56.3,
  "hasHypothesisTest": {
    "@type": "PairedTTest",
    "testStatistic": 44.78, "degreesOfFreedom": 27,
    "pValue": 0.001, "pValueComparator": "evrepo:lessThan" } }
```

### Which test is the node's type

```
HypothesisTest
├── TTest            OneSampleTTest, PairedTTest, TwoSampleTTest, WelchTTest
├── FTest            Anova
├── ChiSquaredTest   McNemarTest, KruskalWallisTest, LogRankTest
├── ZTest
├── FisherExactTest
├── MannWhitneyUTest
├── WilcoxonSignedRankTest
└── WaldTest
```

- **Four classes group tests by the statistic they report.** That is what
  says a `testStatistic` of 8.4 is an F and not a t, which a reader needs
  before turning a test into an effect size. `ZTest` and `ChiSquaredTest` are
  also used directly, for a z-test and for a chi-squared test of independence
  or goodness of fit.
- **Choosing a type.** Use the specific test where the paper names one. Use
  the kind where it reports the statistic and not the test ("t(27) = 2.1").
  Use a plain `HypothesisTest`, with a `name` where there is one, for
  anything else: a bare p-value, or a test with no class here, such as Tukey
  HSD in the example.
- **Only an F-test has a second degrees of freedom.** The domain of
  `denominatorDegreesOfFreedom` is `FTest`.
- **A domain vocabulary can add tests** by declaring its own subclass of
  `HypothesisTest` or of one of the kinds. No change to the core is needed.

### Why classes and not a concept scheme

An earlier version of this proposal had a `TestResult` class with a
`testType` property pointing at a scheme of 14 test concepts.

- **Shapes.** Which properties a test may carry depends on the test. A SHACL
  shape can target a class directly. Conditioning on a concept needs a
  "not this type, or this form" wrapper on every shape, an annotation for a
  form to find the right one, and the scheme loaded beside every record.
- **The kind of statistic had nowhere to go.** It was implied by the test and
  written only in a label. Adding classes for it beside the concepts would
  have said the same thing twice and needed a check to keep them in step.
- **STATO's tests are classes,** so pointing a class at a class is the more
  natural link.

The cost: asking for "all t-tests" means following `rdfs:subClassOf`, and
comparison types are still a concept scheme. Effect size metrics followed in
[effect-size-metrics.md](effect-size-metrics.md).

### Why not TestResult

In medicine a test result is a diagnostic or laboratory result. Diagnostic
accuracy is a gap this model will need to fill, and those words are better
left free for it.

### Why a class and not properties on EffectEstimate

- One estimate often has several tests: a t-test and a non-parametric
  confirmation, or p-values under two multiplicity adjustments.
- Some results are a test with no estimate.
- An F-test has two degrees of freedom, and p is usually a bound.

### Tests against a fixed value: Benchmark

Some results set one Observation against a value the study did not measure: a
prevalence against a national rate, a score against a pass mark, a mean
change against zero. That value is a `Benchmark`.

| Term | Holds |
|------|-------|
| `Benchmark` | The fixed value: what it is and where it came from |
| `comparatorValue` | The number, on the same scale as the Observation |
| `name`, `description` | What the value is |
| `supportingText`, `sourceLocation` | The source sentence and where it is |

The Finding `compares` the Observation and the Benchmark, and the Benchmark
is its `comparator`. So a Finding always compares at least two things, and
reads as "the other minus the comparator" here as everywhere else. See
`examples/one-sample-test.jsonld`.

An earlier version put the number on the test and let a Finding compare a
single Observation. That left the value undocumented, needed an exception to
the rule that a Finding compares two things, and could not hold a comparison
with a benchmark that came with no test.

A group that was itself measured is not a Benchmark. A historical control
cohort with its own count, mean and spread is an Arm with an Observation.

### Relationship to STATO and FHIR

The tests are this ontology's own classes. Each points with `rdfs:seeAlso`
to a term in the Statistical Methods Ontology (STATO) or OBI, as do `pValue`
and the degrees-of-freedom properties. `rdfs:seeAlso` and not
`owl:equivalentClass`, because a `HypothesisTest` here is one test as a paper
reports it, not the statistical method itself. Neither ontology is imported: STATO is built on
an upper ontology and models statistics as classes, not properties, so
importing it would bring hundreds of terms to use sixteen.

The identifiers were looked up in the EBI Ontology Lookup Service on
2026-11-22, and those for `TTest` and `FTest` on 2026-11-30.
`ChiSquaredTest` is a loose fit: STATO splits chi-squared tests by purpose
and ours does not.

The shape follows the FHIR Evidence resource, where a statistic carries nested
attribute estimates such as a p-value.

## What it was tested on

`examples/scale-extension.jsonld` now records all 26 tests the paper reports
for its main results: paired t-tests and Wilcoxon confirmations for each
round, the ANOVA and its three contrasts, and pairwise comparisons under Holm
and Tukey adjustments.

## Rule: no numbers from prose

A HypothesisTest records what the paper reports. If a paper says a result was
"significant" and gives no p-value, no `pValue` is coded, even where the
paper states its alpha. The sentence goes in `supportingText`.

## Deliberately left out

- **Tails, alpha and assumption checks** (Shapiro–Wilk, Levene). Not worth
  structure.
- **A long list of tests.** Anything unlisted uses `name`. Tukey HSD is
  recorded that way in the example.
- **The direction of a test-only result.** The SCALE paper says gender
  "significantly influenced" an outcome without saying which way. A
  HypothesisTest holds the significance; nothing holds the direction. That needs a
  description on Finding, which is a separate question.

## Open points for review

1. A Benchmark has no comparison type, and nothing says its value is on the
   same scale as the Observation it is compared with (60 of 400 against
   0.10). The second is the wider gap of values and units.
2. Where do tests sit that fit a kind only roughly? Kruskal-Wallis and
   log-rank are under `ChiSquaredTest` because their statistics are referred
   to that distribution. A Wald test may report z or chi-squared and sits
   under neither. Rank statistics (U, W) have no kind.
3. Records state only the most specific type. Anything that needs "all
   t-tests" must follow `rdfs:subClassOf`, which not every validator does.
4. Is free text right for `multiplicityAdjustment`, or should it be a small
   scheme matched to STATO as well?
