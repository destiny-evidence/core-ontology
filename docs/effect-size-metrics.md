# Proposal: effect size metrics as classes

Status: proposed, on branch `proposal/effect-size-metrics`. Follows
[hypothesis-tests.md](hypothesis-tests.md), which made the test a class and
said metrics would follow.

## The problem

An EffectEstimate named its metric with `effectSizeMetric`, pointing at one
of eight concepts in `EffectSizeMetricScheme`. That left three gaps.

- **Nothing could check a value against its metric.** An odds ratio of -2, a
  correlation of 1.4 and a correlation with a comparator were all valid. A
  shape that depends on a concept needs a "not this concept, or this form"
  wrapper, and the scheme loaded beside every record. The hypothesis-tests
  proposal set out these costs.
- **A metric with no concept had no label.** `scale-extension` reports a
  normalized (Hake) gain for each round and a partial eta-squared. They were
  numbers with nothing to say what they were.
- **Tests and metrics were modelled two ways.** A reader had to learn that the
  test is the node's type but the metric is a property.

## The design

Which metric an estimate is in is the node's type, as the test is for a
HypothesisTest. `effectSizeMetric`, the scheme and its eight concepts are
removed.

```json
{ "@type": "MeanDifference", "pointEstimate": 53.8,
  "confidenceIntervalLower": 51.4, "confidenceIntervalUpper": 56.3 }
```

```
EffectEstimate
├── MeanDifference
├── StandardisedMeanDifference   CohensD, HedgesG, GlassDelta
├── Ratio                         OddsRatio, RiskRatio
├── RiskDifference
└── Correlation
```

| Was | Is |
|-----|----|
| `effectSizeMetric` `meanDifference` | `MeanDifference` |
| `cohensD`, `hedgesG`, `glassDelta` | `CohensD`, `HedgesG`, `GlassDelta` |
| `oddsRatio`, `riskRatio` | `OddsRatio`, `RiskRatio` |
| `riskDifference` | `RiskDifference` |
| `correlationR` | `Correlation` |
| no concept | a plain `EffectEstimate` with a `name` |

- **Three classes are kinds of metric.** A kind is a family that a paper may
  report without saying which member it used, and its members are all read
  the same way. A standardised mean difference is in standard deviations,
  whichever SD it was divided by. A ratio is above zero, 1 means no
  difference, and its standard error is on the log scale. A correlation lies
  between -1 and 1 and has no comparator. A reader needs to know these things
  before reading a value, as they need to know whether a statistic is t or F.
  Where a shape checks a value, it checks it by kind: `RatioShape` and
  `CorrelationRangeShape`.
- **The two differences have no kind.** `MeanDifference` and `RiskDifference`
  are each a single metric, so there is no family for a paper to name
  instead. They are not grouped together either: a mean difference is in the
  units of the Variable, and a risk difference is a difference between
  proportions.
- **Choosing a type.** Use the specific metric where the paper names one. Use
  the kind where it names only the family: "standardised mean difference",
  "effect size (SD units)". Use a plain `EffectEstimate` with a `name` for
  anything else.
- **`name` now applies to an EffectEstimate,** for a metric with no class.
- **A domain vocabulary can add metrics** by declaring its own subclass.
- The comments now say two things that were only implied before. A ratio's
  `standardError` and `variance` are of its natural logarithm. A ratio above 1
  means the other exceeded the comparator.

### Why the comparison type is not done too

`comparisonType` is still a concept scheme. The catalogue shapes depend on it,
and they read the Finding's own structure, not its values. Making it a class
would change every Finding and every catalogue shape. That is a separate
proposal, if one is wanted.

## Shapes this makes possible

| Shape | Applies to | Rule |
|-------|------------|------|
| `RatioShape` | `Ratio` and its subclasses | Point estimate above 0; both bounds 0 or above, as a paper may round a bound to 0 |
| `CorrelationRangeShape` | `Correlation` | Point estimate and both bounds in [-1, 1] |
| `CorrelationHasNoComparatorShape` | `Correlation` | Its Finding names no comparator |
| `DirectionalEstimateShape` | differences and ratios | If its Finding has a comparison type other than association, the Finding names a comparator |

All of these are SHACL Core. The Finding is reached by walking
`hasEffectEstimate` backwards, so none of them needs SPARQL.
`EffectEstimateShape` names every metric as a target, as
`HypothesisTestShape` does, for validators that do not follow
`rdfs:subClassOf`. Which metric an estimate is in is the node's type, so the
form has no field for it, and has a `name` field instead.

**A difference on a Finding with no comparison type is not checked.**
`scale-extension` has three contrasts between groups of Arms: country, phase
and their interaction. Each carries a mean difference and no comparator,
because one comparator cannot say which Arms are set against which (open
question 8 in [observation-model.md](observation-model.md)). Asking them for a
comparator would reject results the model has no other way to write.

**A difference or a ratio on an association is not checked either.** An
association never has a comparator. Its estimates still have a direction, but
the regression gives it. An odds ratio of 1.4 for age, for example, means the
odds rise 1.4 times with each extra year.

## Relationship to STATO and FHIR

Each class points with `rdfs:seeAlso` to a STATO term. As for tests, the link
is `rdfs:seeAlso` and not `owl:equivalentClass`, and STATO is not imported.
The identifiers were looked up in the EBI Ontology Lookup Service on
2026-12-03. `Ratio` points to "ratio-based measure of association" and
`Correlation` to "correlation coefficient". FHIR's Evidence resource names the
metric with `statisticType`, a coded concept. A FHIR export maps each class to
a code.

## What it was tested on

- Every example and shape snippet now names its metric by type. The examples
  hold 27 mean differences, 4 Cohen's d, a risk ratio and a correlation. The
  snippets in [shapes.md](shapes.md) hold 4 mean differences and a
  correlation.
- `scale-extension`: the four normalized gains and the partial eta-squared are
  plain EffectEstimates with a name. Their `_gap` notes now say that nothing
  knows their scale.
- `migration/v1_to_v2.py` turns a version 1 `effectSizeMetric` into the
  estimate's type, and stops on a metric with no class.
- Six records with one mistake each, all rejected: a ratio of zero or with an
  interval below zero, a correlation out of range, a correlation with a
  comparator, and a typed difference with no comparator. Six records that
  look similar but are valid are all accepted, among them an odds ratio on an
  association, a ratio interval rounded to zero, a risk difference in
  percentage points, and an estimate computed from figures the record does
  not hold.

## Deliberately left out

- **New metrics.** The eight concepts become eight classes and three kinds.
  Anything else uses `name`.
- **That Glass's delta is standardised by the comparator's SD.** It is in the
  comment and not checked.
- **The figures behind a computed estimate.** Nothing checks that the
  Observations it was computed from hold them, or that the arithmetic is
  right. A paper may not give every figure, and the estimate is still worth
  recording.

## Open points for review

1. **The new IRIs differ from the removed ones only in case.**
   `hedgesG` was a concept and `HedgesG` is a class. They are different IRIs,
   and the removed ones are never defined again, but they are easy to
   confuse. The alternative is a suffix, such as `HedgesGEstimate`.
2. **Which metrics come next?** Hazard ratio (a `Ratio`), Spearman's rho (a
   `Correlation`), and a variance-explained kind for eta-squared and R², whose
   values lie in [0, 1]. Normalized gain is common in education research and
   rare elsewhere, so it may belong in a domain vocabulary.
3. **One metric per estimate is not enforced.** An estimate typed both
   `OddsRatio` and `MeanDifference` passes. The classes could be declared
   disjoint, or a shape could count the types, as nothing yet does for tests.
4. **Records state only the most specific type,** as for tests. Asking for
   "all standardised mean differences" means following `rdfs:subClassOf`.
5. **The log-scale standard error of a ratio is now stated.** Records that
   gave the standard error of the ratio itself would be misread. The one
   ratio in the examples, in `pooled-arms`, gives an interval and no standard
   error.
6. **A risk difference's scale is not recorded.** Papers give it as a
   fraction (0.125) or in percentage points (12.5), and it is recorded as
   given, so its range is not checked. Nothing says which of the two a value
   is. This is the same gap as a percentage on an Observation (open question
   10 in [observation-model.md](observation-model.md)).
