# Experiment: statistics as nodes

Status: an experiment on branch `experiment/observation-statistics`. Not a
proposal yet. It exists to be tested against real papers.

## The problem

An Observation holds its numbers in fixed slots: `mean`, `sd`, `se`, `events`
and a confidence interval. Across eleven papers coded as a stress test, 37%
of 831 Observations held no usable result. Some of that is papers reporting
nothing. Much of it is papers reporting a number with no slot to put it in: a
percentage with no count, a median, a range, a Kaplan-Meier probability.

Adding a slot for each does not fix three further problems. Nothing says what
an interval is an interval of. Nothing states a unit or scale, so 14.8
percentage points and 0.148 look alike. And `events` means people with the
outcome in one paper and episodes in another.

## The design

An Observation says what was measured, on whom, when and where. Each number it
reports is a `Statistic`.

| Term | Holds |
|------|-------|
| `hasStatistic` | Observation → Statistic, any number of them |
| the Statistic's type | What kind of number: `Mean`, `Median`, `Proportion`, `Count`, `StandardDeviation`, `StandardError` |
| `value` | The number, as printed |
| `unit` | The unit or scale: `%`, `fraction`, `L/min`, `days`, `participants`, `episodes` |
| `hasInterval` | Statistic → Interval: `ConfidenceInterval`, `InterquartileRange`, `Range` |
| `lowerBound`, `upperBound`, `level` | The interval's bounds, and the level of a confidence interval |
| `name` | On a plain `Statistic` or `Interval`, what it is when no class fits |

What stays on the Observation: `measures` or `concerns`, `hasTimePoint`,
`hasPopulation`, `hasSetting`, `n` and `unitOfAnalysis` (how many units the
measurement rests on), `description`, `supportingText`, `sourceLocation`.

What this experiment stops using on an Observation: `mean`, `sd`, `se`,
`events`, `confidenceIntervalLower`, `confidenceIntervalUpper`. They are still
defined, so the older examples still pass.

`unit` also applies to an `EffectEstimate`, so a risk difference can say
whether it is in percentage points. Nothing else about EffectEstimate changes
here.

## How to write the common cases

A mean and its standard deviation:

```json
{ "@type": "Observation", "measures": { "@id": "_:fluency" }, "n": 60,
  "hasStatistic": [
    { "@type": "Mean", "value": 42.0, "unit": "words per minute" },
    { "@type": "StandardDeviation", "value": 9.5 } ] }
```

A yes/no outcome where the paper prints the count and the percentage. Both
are recorded, because the paper printed both and they do not always agree:

```json
{ "@type": "Observation", "measures": { "@id": "_:abstinent" }, "n": 257,
  "hasStatistic": [
    { "@type": "Count", "value": 104, "unit": "participants" },
    { "@type": "Proportion", "value": 40.5, "unit": "%" } ] }
```

A percentage with no count. The Observation is no longer empty:

```json
{ "@type": "Observation", "measures": { "@id": "_:forward_transition" },
  "hasStatistic": { "@type": "Proportion", "value": 31.2, "unit": "%" } }
```

A median with its quartiles:

```json
{ "@type": "Observation", "measures": { "@id": "_:feno" },
  "hasStatistic": { "@type": "Median", "value": 23.5, "unit": "ppb",
    "hasInterval": { "@type": "InterquartileRange", "lowerBound": 12.1, "upperBound": 44.0 } } }
```

A number with no class, such as a Kaplan-Meier probability:

```json
{ "@type": "Observation", "measures": { "@id": "_:exacerbation" },
  "hasStatistic": { "@type": "Statistic", "name": "Kaplan-Meier probability of an exacerbation",
    "value": 31, "unit": "%",
    "hasInterval": { "@type": "ConfidenceInterval", "level": 0.95, "lowerBound": 21, "upperBound": 43 } } }
```

## Rules

- **Record what is printed, on the scale it is printed.** Do not convert a
  percentage to a fraction or a count. Do not compute a count from a
  percentage and an `n`.
- **A `Proportion` and a `Count` always state a `unit`.** For a Proportion it
  is `%` or `fraction`. For a Count it says what is counted.
- **An interval belongs to the Statistic it is around.** A confidence interval
  for a proportion goes on the Proportion.
- **`n` is still the units the measurement rests on.** A Count is how many of
  them had the outcome.
- **A plain `Statistic` needs a `name`.**

## Known limits of this sketch

- It says nothing about analysis sets or imputation: what `n` means when
  dropouts are counted as failures.
- A variable with several levels is still several Variables.
- The class list is short on purpose. Rates, variances and percentiles other
  than quartiles are plain Statistics with a name.
- The most common case gets heavier: a mean, an SD and an n were three
  properties and are now two nodes and a property.
- Two Observations of the same thing can now differ only in which statistics
  they chose to report.
