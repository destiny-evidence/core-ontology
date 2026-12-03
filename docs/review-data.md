# Proposal: Terms a review's data needs

Status: proposed, on branch `proposal/terms-from-review-data`. Builds on
[study-level-observations.md](study-level-observations.md). Adds terms and
widens one.

## Where this comes from

A Cochrane review's study data was converted into this model and back again,
mechanically. Nine studies went through. The conversion needed terms of its
own wherever the core had no place for something. Most of those were
references and free text, which are not this ontology's business. Five were
gaps, and they are added here, with one found beside them.

The example is `examples/shared-concepts.jsonld`.

## What is added

### A name for the study

`name` now applies to an Investigation. A review knows each study by a short
name, such as "Harrison 2004", and a record had nowhere to put it.

### Ratios on the log scale

| Added | Why |
|-------|-----|
| `hazardRatio`, `rateRatio` | Common measures that had no metric |
| `logOddsRatio`, `logRiskRatio`, `logHazardRatio`, `logRateRatio` | The scale a ratio's standard error is given on |

A ratio and its logarithm are different numbers: no difference is 1 for one
and 0 for the other. So the log is its own metric, and each points at its
ratio with `skos:related`. A record states the one the figure is in. A paper
that prints "risk ratio 0.95 (0.55 to 1.64)" is recorded as `riskRatio`. An
estimate with a standard error on the log scale is recorded as `logRiskRatio`.

### Unit and direction on a Variable

| Term | Holds |
|------|-------|
| `measurementUnit` | What this study recorded the Variable in: days, mmHg, points |
| `desirableDirection` | Whether more of it is better or worse |

`desirableDirection` takes `higherIsBetter`, `lowerIsBetter` or
`neitherIsBetter`. For a count of events, more of it means more events, so
treatment failure is `lowerIsBetter`.

Both sit on the study's own Variable. Two studies may record the same thing
in different units, and the unit is part of how that study measured it.

`desirableDirection` is about the measure. It says nothing about a result.
The direction of an effect is read from the estimate.

`measurementUnit` is not `unitOfAnalysis`. One says what a value is measured
in; the other says what a count counts.

### The link to a shared concept

A Variable is the measure as one study used it. The ontology has always said
that a domain vocabulary links each study's Variable to a shared concept, and
that the link is where results are joined across studies. There was no
property for that link. `sharedConcept` is that property.

```json
{ "@type": "Outcome", "name": "Started oral prednisolone",
  "sharedConcept": { "@id": "review:outcome-treatment-failure" } }
```

It applies to a Variable and to an Intervention. Those are the two places the
review's data needed it. It may be stated more than once, because a study's
Variable may be a case of concepts in several vocabularies.

The shapes check only that it points at an IRI. They cannot check the concept
exists, because the vocabulary it lives in is not part of the record.

### A level for an Observation's interval

An Observation could hold a confidence interval but not its level, which only
an EffectEstimate could state. `confidenceLevel` now applies to both. Without
it an arm's "6.8 (5.7 to 7.9)" could be a 90% interval or a 95% one.

## How a review's vocabulary uses it

A review, a project or a community keeps its concepts in its own vocabulary,
separate from the core. The pattern the core uses for its own schemes works
there too:

1. A concept scheme for each kind of concept.
2. A class for the scheme's concepts, a subclass of `skos:Concept`.
3. A property whose range is that class.

For outcomes and interventions, that property can be declared as a
sub-property of `sharedConcept`. A question asked through `sharedConcept` then
reaches every vocabulary's concepts, provided the reader applies
`rdfs:subPropertyOf`. Plain SHACL and plain SPARQL do not, so a record that
needs to be read without inference should state `sharedConcept` itself.

The other coded properties a review attaches, such as study design or funding,
are the vocabulary's own. They say where they attach by their domain. The core
adds nothing for them: its shapes are open, and a record carrying them passes.

## Still open

- **Whether `sharedConcept` should reach further.** A Population or a Setting
  could point at a shared concept in the same way. The data that prompted
  this needed only Variables and Interventions.
- **A standardised mean difference of no stated kind.** The core has Hedges'
  g, Cohen's d and Glass's delta. A review that records "SMD" without saying
  which has no metric to use.
- **Whether a Variable is dichotomous or continuous.** Reviews record this.
  It is left for the work on kinds of Observation.
- **Figures as entered beside figures as converted.** A review often derives
  a standard deviation from an interval, or a log odds ratio from counts.
  Only an EffectEstimate can say where its value came from, with
  `estimateSource`. An Observation cannot.
- **Nothing ties a log metric's figures to its scale.** A record can state
  `logOddsRatio` with a confidence interval given for the ratio itself.
- **Crossover trials.** Two of the nine studies were crossovers. They convert
  as two ordinary Arms, which is how the review's data holds them, and nothing
  says the same people are in both.
