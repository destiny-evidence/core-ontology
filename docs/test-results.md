# Proposal: test results

Status: proposed, on branch `proposal/test-result` against the version 2
pre-release.

## The problem

Papers report hypothesis tests (t, F, p) alongside or instead of effect
estimates. The core had nowhere to put them. That loses two things a synthesis
needs: the means to back-compute a standard error or effect size when a paper
gives only a test, and any result that is reported as a test and nothing else.

## The design

A `TestResult` records one reported test. It hangs off the `EffectEstimate` it
tests, or off the `Finding` when the paper gives no estimate.

| Term | Holds |
|------|-------|
| `hasTestResult` | Finding or EffectEstimate → TestResult, any number |
| `testType` | Which test, from `StatisticalTestScheme` |
| `name` | The test's name when it has no concept in the scheme |
| `testStatistic` | The t, F, z, chi-square or W value |
| `degreesOfFreedom` | Degrees of freedom; the numerator for an F-test |
| `denominatorDegreesOfFreedom` | For an F-test |
| `pValue` | The number reported |
| `pValueComparator` | `lessThan` or `greaterThan` when the paper gives a bound; absent means exact |
| `comparatorValue` | The fixed value tested against in a one-sample test |
| `multiplicityAdjustment` | Holm, Bonferroni, Tukey HSD… as free text |

```json
{ "@type": "EffectEstimate", "pointEstimate": 53.8,
  "confidenceIntervalLower": 51.4, "confidenceIntervalUpper": 56.3,
  "hasTestResult": {
    "@type": "TestResult", "testType": "evrepo:pairedTTest",
    "testStatistic": 44.78, "degreesOfFreedom": 27,
    "pValue": 0.001, "pValueComparator": "evrepo:lessThan" } }
```

### Why a class and not properties on EffectEstimate

- One estimate often has several tests: a t-test and a non-parametric
  confirmation, or p-values under two multiplicity adjustments.
- Some results are a test with no estimate.
- An F-test has two degrees of freedom, and p is usually a bound.

### One-sample tests

A Finding compares at least two Observations. The one exception is a test of
a single Observation against a fixed value, such as a prevalence against a
benchmark. The Finding then compares one Observation and its TestResult must
state the `comparatorValue`. See `examples/one-sample-test.jsonld`.

### Relationship to STATO and FHIR

Test types are this ontology's own concepts. Each carries a `skos:exactMatch`
(or `closeMatch`) to a term in the Statistical Methods Ontology (STATO) or
OBI, and `pValue` and the degrees-of-freedom properties point to their STATO
classes with `rdfs:seeAlso`. Neither ontology is imported: STATO is built on
an upper ontology and models statistics as classes, not properties, so
importing it would bring hundreds of terms to use fourteen.

The identifiers were looked up in the EBI Ontology Lookup Service on
2026-11-22. `chiSquareTest` is a close match only: STATO splits chi-square
tests by purpose and ours does not.

The shape follows the FHIR Evidence resource, where a statistic carries nested
attribute estimates such as a p-value.

## What it was tested on

`examples/scale-extension.jsonld` now records all 26 tests the paper reports
for its main results: paired t-tests and Wilcoxon confirmations for each
round, the ANOVA and its three contrasts, and pairwise comparisons under Holm
and Tukey adjustments.

## Rule: no numbers from prose

A TestResult records what the paper reports. If a paper says a result was
"significant" and gives no p-value, no `pValue` is coded, even where the
paper states its alpha. The sentence goes in `supportingText`.

## Deliberately left out

- **Tails, alpha and assumption checks** (Shapiro–Wilk, Levene). Not worth
  structure.
- **A long list of tests.** Anything unlisted uses `name`. Tukey HSD is
  recorded that way in the example.
- **The direction of a test-only result.** The SCALE paper says gender
  "significantly influenced" an outcome without saying which way. A TestResult
  holds the significance; nothing holds the direction. That needs a
  description on Finding, which is a separate question.

## Open points for review

1. Should `testStatistic` say which statistic it is, or is `testType` enough?
   A Wald test may report z or chi-square.
2. Is free text right for `multiplicityAdjustment`, or should it be a small
   scheme matched to STATO as well?
