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

- **Three classes group metrics by the scale their values are on.** A ratio
  is above zero and its standard error is on the log scale. A correlation lies
  between -1 and 1 and has no direction. The standardised mean differences
  share a unit, the standard deviation. A shape needs to know these things
  before it can check a value, as a reader needs to know whether a statistic
  is t or F.
- **Choosing a type.** Use the specific metric where the paper names one. Use
  the kind where it names only the family: "standardised mean difference",
  "effect size (SD units)". Use a plain `EffectEstimate` with a `name` for
  anything else.
- **`name` now applies to an EffectEstimate,** for a metric with no class.
- **A domain vocabulary can add metrics** by declaring its own subclass.
- The comments now say two things that were only implied before. A ratio's
  `standardError` and `variance` are of its natural logarithm. A ratio above 1
  means the other exceeded the comparator.

### Why the estimate's type and not a metric class pointed at

`effectSizeMetric` could have kept its name and pointed at a class instead of
a concept. That was not chosen, for three reasons.

- An estimate is in exactly one metric. The metric is what it is, not
  something it refers to.
- A shape targets the node it checks. With a pointer, every rule would start
  by walking `effectSizeMetric` and testing the class at the other end.
- It is how tests are written.

### Why the comparison type is not done too

`comparisonType` is still a concept scheme. The catalogue shapes depend on it,
and they read the Finding's own structure, not its values. Making it a class
would change every Finding and every catalogue shape. That is a separate
proposal, if one is wanted.

## Shapes this makes possible

| Shape | Applies to | Rule |
|-------|------------|------|
| `RatioShape` | `Ratio` and its subclasses | Point estimate and both bounds above 0 |
| `BetweenMinusOneAndOneShape` | `RiskDifference`, `Correlation` | Point estimate and both bounds in [-1, 1] |
| `CorrelationHasNoComparatorShape` | `Correlation` | Its Finding names no comparator |
| `DirectionalEstimateShape` | differences and ratios | If its Finding has a comparison type, the Finding names a comparator |
| `ComputedMeanDifferenceShape` | `MeanDifference` | Computed from summary statistics: derived from Observations that each have a mean |
| `ComputedStandardisedMeanDifferenceShape` | the SMD family | The same, with an SD or SE as well |
| `ComputedProportionsShape` | ratios, `RiskDifference` | The same, with events and n |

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
  hold 27 mean differences, 4 Cohen's d and a correlation. The snippets in
  [shapes.md](shapes.md) hold 4 mean differences and a correlation.
- `scale-extension`: the four normalized gains and the partial eta-squared are
  plain EffectEstimates with a name. Their `_gap` notes now say that nothing
  knows their scale.
- `migration/v1_to_v2.py` turns a version 1 `effectSizeMetric` into the
  estimate's type, and stops on a metric with no class.
- Ten records with one mistake each, all rejected: a ratio of zero or with an
  interval below zero, a risk difference or a correlation out of range, a
  correlation with a comparator, a typed difference with no comparator, and
  estimates computed from Observations without the figures they need. Three
  records that look similar but are valid are all accepted.

## Deliberately left out

- **New metrics.** The eight concepts become eight classes and three kinds.
  Anything else uses `name`.
- **That Glass's delta is standardised by the comparator's SD.** It is in the
  comment and not checked.
- **That a computed estimate matches its Observations.** The shapes check
  that the figures are there, not the arithmetic.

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
   gave the standard error of the ratio itself would be misread. None of the
   examples has a ratio.
