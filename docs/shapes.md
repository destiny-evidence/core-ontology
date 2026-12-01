# Shapes

The model allows the same study to be written down in more than one way.
This catalogue fixes one way for each kind of result we expect to see. Each
shape has a rule, a figure, an example, and, where it has a comparison type, a check
that runs on every example (`tests/test_examples.py`).

A record that does not match a shape is still a valid record. The catalogue
says what coders should produce and what readers can rely on.

Status: part of the proposal on `proposal/finding-description-and-type`. The
shapes are checked by `tests/test_examples.py`, and shapes 2 to 7 are also
written as SHACL in `shapes/evrepo-core-shapes.ttl`
(see [core-shapes.md](core-shapes.md)).

## Reading the figures

Each shape below has a figure and the same thing as JSON-LD. The figures are
drawn from that JSON-LD by `docs/build_shape_figures.py`, and the snippets
are checked like every other example. Their values are made up for illustration.

Groups are rows: an Arm, a subgroup within one, or the study as a whole. Times are columns, or Variables where there is only one time.
A Finding sits to the right of what it compares, and the heavier arrow marks
its comparator. A dashed box is something the paper gives no figures for.

## Catalogue

| # | Shape | Comparison type | Checked | Example |
|---|-------|-----------------|---------|---------|
| 1 | Result with no comparison, for a group or for the whole study | none: no Finding | by the base rule | `scale-extension` (women attending) |
| 2 | Between groups | `betweenGroups` | yes | `two-arm-trial` |
| 3 | Change over time | `changeOverTime` | yes | `scale-extension` (gain per round) |
| 4 | Difference in differences | `differenceInDifferences` | yes | `did-cluster-trial`, `scale-extension` (round vs round) |
| 5 | Association | `association` | yes | none yet |
| 6 | Comparison reported without figures | any | by its type | `scale-extension` (heard, by gender) |
| 7 | Comparison against a benchmark | none yet | by the base rules and the Benchmark rule | `one-sample-test` |

Two base rules apply to every Finding, typed or not:

- It compares at least two things.
- **If it names a `comparator`, it compares exactly two**: the comparator and
  one other. It then reads as "the other minus the comparator", with nothing
  left to convention. A Finding over more than two things has no comparator.

## What gets structure

Not everything a paper reports is worth writing as Observations and Findings.
Structure costs nodes, and nodes with nothing in them make a record harder to
read without making it more useful.

- **A comparison the paper reports is written, with or without figures.** Two
  groups compared, with the result given only in words or as a p-value, is
  shape 6: the Observations are empty and the Finding says what was found.
- **Nothing is built only to hold up something else, unless that something
  reports a number.** A difference in differences needs a change Finding for
  each group, and an interaction needs an effect within each subgroup. Where
  the paper does not report those inner results, they are empty, and they are
  written only when the Finding above them reports an effect estimate or a
  test statistic. A p-value alone, or a sentence, is not enough.
- **What is left out is still noted.** "None of the seven interaction terms
  was significant" goes in the `description` of the Finding it qualifies,
  with the source sentence in `supportingText`. That the paper tested it, and
  what it said, is kept; the scaffolding is not.

The test for the second rule: would a synthesis use this result? An estimate
or a test statistic can be pooled or converted. "p = 0.84" for an interaction
cannot, and a third of one test record was empty nodes built to hold results
like it.

The example checks enforce the second rule: a Finding that compares a Finding
with nothing in it must report an estimate or a test statistic.

## 1. Result with no comparison

Prevalence, a descriptive statistic, a qualitative observation.

- One Arm, one Observation with its TimePoint and the Variable it measures.
- **No Finding.** A Finding is a comparison.

<!-- shape: 1-no-comparison | One Arm with one Observation and no Finding. -->
![One Arm with one Observation and no Finding.](img/shapes/1-no-comparison.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": {
    "@type": "Arm",
    "name": "Year 3 pupils",
    "hasObservation": {
      "@type": "Observation",
      "measures": { "@type": "Outcome", "name": "Reading at benchmark" },
      "events": 54,
      "n": 120
    }
  }
}
```

</details>
<!-- /shape -->

### A result for the whole study

Figures pooled across the Arms, a whole-sample column in a baseline table, or
a result about no group of units at all, such as an agreement signed.

- The Observation belongs to the Investigation, not to an Arm.
- A study with one group keeps that group as an Arm. Observations on the
  Investigation sit beside the Arms, never in place of them.
- A result pooled across some of the Arms but not all also belongs to the
  Investigation, and states a Population that the pooled Arms' Populations
  are part of.

<!-- shape: 1-whole-study | Two Arms with one Observation each, and a third Observation that belongs to the study as a whole. No Finding. -->
![Two Arms with one Observation each, and a third Observation that belongs to the study as a whole. No Finding.](img/shapes/1-whole-study.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "n": 118,
  "hasArm": [
    {
      "@type": "Arm",
      "name": "Programme",
      "n": 60,
      "hasObservation": {
        "@type": "Observation",
        "measures": { "@id": "_:age", "@type": "Characteristic", "name": "Age in years" },
        "hasTimePoint": { "@id": "_:baseline", "@type": "TimePoint", "name": "baseline" },
        "n": 60,
        "mean": 8.4,
        "sd": 0.6
      }
    },
    {
      "@type": "Arm",
      "name": "Control",
      "n": 58,
      "hasObservation": {
        "@type": "Observation",
        "measures": { "@id": "_:age" },
        "hasTimePoint": { "@id": "_:baseline" },
        "n": 58,
        "mean": 8.5,
        "sd": 0.7
      }
    }
  ],
  "hasObservation": {
    "@type": "Observation",
    "name": "All participants",
    "measures": { "@id": "_:age" },
    "hasTimePoint": { "@id": "_:baseline" },
    "n": 118,
    "mean": 8.45,
    "sd": 0.65
  }
}
```

</details>
<!-- /shape -->

## 2. Between groups

Treatment against control; exposed against unexposed; any groups compared at
the same time.

- An Observation of the same Variable for each group.
- The Finding compares Observations from at least two Arms.
- The Observations are at the same time: where they state a TimePoint, it
  is the same one. Two groups at different times is not this shape.
- `comparator` names the Observation of the group compared against, and the
  Finding then compares exactly two Observations. Omit it for a test across
  several arms, such as a one-way ANOVA or a chi-squared test, which has no
  single comparator.
- **A group is an Arm, or a subgroup within one.** An Arm is a group the
  design creates: by allocation, by exposure, or by recruiting it separately.
  A subgroup is a split of an Arm by a characteristic of its members, such as
  girls and boys. It is not an Arm. Its Observations sit on the Arm they are
  part of and state their own Population, which is a sub-population of the
  Arm's.
- A between-groups Finding compares Observations of at least two groups:
  different Arms, or different Populations within one Arm.
- A study that sets one kind of person against another without doing
  anything different to them, such as a survey comparing women and men, has
  one Arm and two subgroups.
- **More than two arms.** Write one Finding for each contrast the paper
  reports, usually each treatment against control. They share the control's
  Observation as their `comparator`, which also shows that the estimates are
  not independent. Write a single Finding across all the arms, with no
  comparator, only where the paper reports one, such as an overall test.
  See `examples/multi-arm-trial.jsonld`.

<!-- shape: 2-between-groups | Two Arms with one Observation each. A Finding compares the two, and its comparator is the control Arm's Observation. -->
![Two Arms with one Observation each. A Finding compares the two, and its comparator is the control Arm's Observation.](img/shapes/2-between-groups.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": [
    {
      "@type": "Arm",
      "name": "Programme",
      "hasObservation": {
        "@id": "_:programme",
        "@type": "Observation",
        "measures": { "@id": "_:fluency", "@type": "Outcome", "name": "Reading fluency" },
        "hasTimePoint": { "@id": "_:endline", "@type": "TimePoint", "name": "endline" },
        "n": 60,
        "mean": 42.0,
        "sd": 9.5
      }
    },
    {
      "@type": "Arm",
      "name": "Control",
      "hasObservation": {
        "@id": "_:control",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:endline" },
        "n": 58,
        "mean": 38.0,
        "sd": 9.1
      }
    }
  ],
  "hasFinding": {
    "@type": "Finding",
    "comparisonType": { "@id": "https://vocab.evidence-repository.org/betweenGroups" },
    "compares": [ { "@id": "_:programme" }, { "@id": "_:control" } ],
    "comparator": { "@id": "_:control" },
    "hasEffectEstimate": {
      "@type": "EffectEstimate",
      "pointEstimate": 4.0,
      "effectSizeMetric": { "@id": "https://vocab.evidence-repository.org/meanDifference" }
    }
  }
}
```

</details>
<!-- /shape -->

Subgroups within one Arm:

<!-- shape: 2-between-subgroups | One Arm with two Observations, each stating its own Population: girls and boys. A Finding compares the two, and its comparator is the boys' Observation. -->
![One Arm with two Observations, each stating its own Population: girls and boys. A Finding compares the two, and its comparator is the boys' Observation.](img/shapes/2-between-subgroups.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": {
    "@type": "Arm",
    "name": "Year 3 pupils",
    "hasPopulation": { "@id": "_:pupils", "@type": "Population", "name": "Year 3 pupils" },
    "hasObservation": [
      {
        "@id": "_:girls_score",
        "@type": "Observation",
        "measures": { "@id": "_:fluency", "@type": "Outcome", "name": "Reading fluency" },
        "hasTimePoint": { "@id": "_:endline", "@type": "TimePoint", "name": "endline" },
        "hasPopulation": { "@type": "Population", "name": "Girls", "subPopulationOf": { "@id": "_:pupils" } },
        "n": 62,
        "mean": 44.0,
        "sd": 9.2
      },
      {
        "@id": "_:boys_score",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:endline" },
        "hasPopulation": { "@type": "Population", "name": "Boys", "subPopulationOf": { "@id": "_:pupils" } },
        "n": 58,
        "mean": 40.0,
        "sd": 9.6
      }
    ]
  },
  "hasFinding": {
    "@type": "Finding",
    "comparisonType": { "@id": "https://vocab.evidence-repository.org/betweenGroups" },
    "compares": [ { "@id": "_:girls_score" }, { "@id": "_:boys_score" } ],
    "comparator": { "@id": "_:boys_score" },
    "hasEffectEstimate": {
      "@type": "EffectEstimate",
      "pointEstimate": 4.0,
      "effectSizeMetric": { "@id": "https://vocab.evidence-repository.org/meanDifference" }
    }
  }
}
```

</details>
<!-- /shape -->

A test across several groups has no comparator:

<!-- shape: 2-between-several-groups | Three Arms with one Observation each. A Finding compares all three and names no comparator. -->
![Three Arms with one Observation each. A Finding compares all three and names no comparator.](img/shapes/2-between-several-groups.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": [
    {
      "@type": "Arm",
      "name": "Programme",
      "hasObservation": {
        "@id": "_:programme",
        "@type": "Observation",
        "measures": { "@id": "_:fluency", "@type": "Outcome", "name": "Reading fluency" },
        "hasTimePoint": { "@id": "_:endline", "@type": "TimePoint", "name": "endline" },
        "mean": 42.0,
        "sd": 9.5
      }
    },
    {
      "@type": "Arm",
      "name": "Programme with coaching",
      "hasObservation": {
        "@id": "_:coaching",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:endline" },
        "mean": 45.5,
        "sd": 9.8
      }
    },
    {
      "@type": "Arm",
      "name": "Control",
      "hasObservation": {
        "@id": "_:control",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:endline" },
        "mean": 38.0,
        "sd": 9.1
      }
    }
  ],
  "hasFinding": {
    "@type": "Finding",
    "name": "Overall test across the three groups",
    "comparisonType": { "@id": "https://vocab.evidence-repository.org/betweenGroups" },
    "compares": [ { "@id": "_:programme" }, { "@id": "_:coaching" }, { "@id": "_:control" } ],
    "description": "Reading fluency at endline differed between the three groups.",
    "hasHypothesisTest": {
      "@type": "Anova",
      "testStatistic": 8.4,
      "degreesOfFreedom": 2,
      "denominatorDegreesOfFreedom": 177,
      "pValue": 0.001,
      "pValueComparator": { "@id": "https://vocab.evidence-repository.org/lessThan" }
    }
  }
}
```

</details>
<!-- /shape -->

## 3. Change over time

Pre against post, with or without a control.

- **One group observed more than once**, each at its own TimePoint. Not one
  Arm per time point.
- The Finding compares Observations of that one group.
- A change between two times compares two Observations, and `comparator`
  names the earlier one.
- A test across more than two times, such as a repeated-measures ANOVA, has
  no comparator.

<!-- shape: 3-change-over-time | One Arm observed at baseline and endline. A Finding compares the two Observations, and its comparator is the baseline. -->
![One Arm observed at baseline and endline. A Finding compares the two Observations, and its comparator is the baseline.](img/shapes/3-change-over-time.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": {
    "@type": "Arm",
    "name": "Programme",
    "hasObservation": [
      {
        "@id": "_:baseline_score",
        "@type": "Observation",
        "measures": { "@id": "_:fluency", "@type": "Outcome", "name": "Reading fluency" },
        "hasTimePoint": { "@id": "_:baseline", "@type": "TimePoint", "name": "baseline" },
        "mean": 30.0,
        "sd": 8.8
      },
      {
        "@id": "_:endline_score",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:endline", "@type": "TimePoint", "name": "endline", "follows": { "@id": "_:baseline" } },
        "mean": 42.0,
        "sd": 9.5
      }
    ]
  },
  "hasFinding": {
    "@type": "Finding",
    "comparisonType": { "@id": "https://vocab.evidence-repository.org/changeOverTime" },
    "compares": [ { "@id": "_:endline_score" }, { "@id": "_:baseline_score" } ],
    "comparator": { "@id": "_:baseline_score" },
    "hasEffectEstimate": {
      "@type": "EffectEstimate",
      "pointEstimate": 12.0,
      "effectSizeMetric": { "@id": "https://vocab.evidence-repository.org/meanDifference" }
    }
  }
}
```

</details>
<!-- /shape -->

A test across more than two times has no comparator:

<!-- shape: 3-change-over-several-times | One Arm observed in three terms. A Finding compares all three Observations and names no comparator. -->
![One Arm observed in three terms. A Finding compares all three Observations and names no comparator.](img/shapes/3-change-over-several-times.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": {
    "@type": "Arm",
    "name": "Programme",
    "hasObservation": [
      {
        "@id": "_:score_1",
        "@type": "Observation",
        "measures": { "@id": "_:fluency", "@type": "Outcome", "name": "Reading fluency" },
        "hasTimePoint": { "@id": "_:term 1", "@type": "TimePoint", "name": "term 1" },
        "mean": 30.0,
        "sd": 8.8
      },
      {
        "@id": "_:score_2",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:term 2", "@type": "TimePoint", "name": "term 2", "follows": { "@id": "_:term 1" } },
        "mean": 36.5,
        "sd": 9.0
      },
      {
        "@id": "_:score_3",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:term 3", "@type": "TimePoint", "name": "term 3", "follows": { "@id": "_:term 2" } },
        "mean": 42.0,
        "sd": 9.5
      }
    ]
  },
  "hasFinding": {
    "@type": "Finding",
    "name": "Overall test across the three terms",
    "comparisonType": { "@id": "https://vocab.evidence-repository.org/changeOverTime" },
    "compares": [ { "@id": "_:score_1" }, { "@id": "_:score_2" }, { "@id": "_:score_3" } ],
    "description": "Reading fluency differed between the three terms.",
    "hasHypothesisTest": {
      "@type": "Anova",
      "testStatistic": 21.3,
      "degreesOfFreedom": 2,
      "denominatorDegreesOfFreedom": 118,
      "pValue": 0.001,
      "pValueComparator": { "@id": "https://vocab.evidence-repository.org/lessThan" }
    }
  }
}
```

</details>
<!-- /shape -->

## 4. Difference in differences

The change in one group compared with the change in another. The groups are
usually Arms; they may be subgroups within one Arm.

- Write each group's change as a change-over-time Finding between two times
  (shape 3).
- The difference in differences is a Finding that compares those two
  Findings and names the comparator group's change with `comparator`.
- It never compares Observations directly.
- Both changes are between the same two TimePoints, and both start from the
  same one.

The estimate then reads, with every step stated in the record, as

    (other group: later − earlier) − (comparator group: later − earlier)

<!-- shape: 4-difference-in-differences | Two Arms observed at baseline and endline. Each Arm has a change-over-time Finding whose comparator is its baseline. A third Finding compares the two changes, and its comparator is the control Arm's change. -->
![Two Arms observed at baseline and endline. Each Arm has a change-over-time Finding whose comparator is its baseline. A third Finding compares the two changes, and its comparator is the control Arm's change.](img/shapes/4-difference-in-differences.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": [
    {
      "@type": "Arm",
      "name": "Programme",
      "hasObservation": [
        {
          "@id": "_:programme_baseline",
          "@type": "Observation",
          "measures": { "@id": "_:fluency", "@type": "Outcome", "name": "Reading fluency" },
          "hasTimePoint": { "@id": "_:baseline", "@type": "TimePoint", "name": "baseline" },
          "mean": 30.0
        },
        {
          "@id": "_:programme_endline",
          "@type": "Observation",
          "measures": { "@id": "_:fluency" },
          "hasTimePoint": { "@id": "_:endline", "@type": "TimePoint", "name": "endline", "follows": { "@id": "_:baseline" } }
        }
      ]
    },
    {
      "@type": "Arm",
      "name": "Control",
      "hasObservation": [
        {
          "@id": "_:control_baseline",
          "@type": "Observation",
          "measures": { "@id": "_:fluency" },
          "hasTimePoint": { "@id": "_:baseline" },
          "mean": 29.0
        },
        {
          "@id": "_:control_endline",
          "@type": "Observation",
          "measures": { "@id": "_:fluency" },
          "hasTimePoint": { "@id": "_:endline" }
        }
      ]
    }
  ],
  "hasFinding": [
    {
      "@id": "_:programme_change",
      "@type": "Finding",
      "comparisonType": { "@id": "https://vocab.evidence-repository.org/changeOverTime" },
      "compares": [ { "@id": "_:programme_endline" }, { "@id": "_:programme_baseline" } ],
      "comparator": { "@id": "_:programme_baseline" }
    },
    {
      "@id": "_:control_change",
      "@type": "Finding",
      "comparisonType": { "@id": "https://vocab.evidence-repository.org/changeOverTime" },
      "compares": [ { "@id": "_:control_endline" }, { "@id": "_:control_baseline" } ],
      "comparator": { "@id": "_:control_baseline" }
    },
    {
      "@type": "Finding",
      "comparisonType": { "@id": "https://vocab.evidence-repository.org/differenceInDifferences" },
      "compares": [ { "@id": "_:programme_change" }, { "@id": "_:control_change" } ],
      "comparator": { "@id": "_:control_change" },
      "hasEffectEstimate": {
        "@type": "EffectEstimate",
        "pointEstimate": 7.1,
        "effectSizeMetric": { "@id": "https://vocab.evidence-repository.org/meanDifference" }
      }
    }
  ]
}
```

</details>
<!-- /shape -->

**If the paper reports only the estimate**, the two change Findings carry no
figures. They are still written, because they are what says which
measurement is subtracted from which. If the paper reports no estimate and no
test statistic either, only a p-value or a sentence, the difference in
differences is not written at all: see "What gets structure". The same goes for Observations the
paper does not report: they are included without statistics.

**More than two arms.** The comparator Arm's change is written once and
shared by every contrast against it. See `examples/multi-arm-trial.jsonld`.

**A contrast with no time structure is not this shape.** A source that gives
only one arm against another and an estimate, as a Cochrane data package
does, is written as between groups (shape 2), whatever method produced the
estimate.

## 5. Association

Correlation, or a regression of one measure on another, within one group.

- One Arm, with an Observation for each measure.
- The Finding compares Observations of at least two Variables.
- No comparator.

<!-- shape: 5-association | One Arm with an Observation of each of two Variables. A Finding compares the two and names no comparator. -->
![One Arm with an Observation of each of two Variables. A Finding compares the two and names no comparator.](img/shapes/5-association.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": {
    "@type": "Arm",
    "name": "Year 3 pupils",
    "hasObservation": [
      {
        "@id": "_:attendance",
        "@type": "Observation",
        "measures": { "@type": "Outcome", "name": "Attendance" }
      },
      {
        "@id": "_:fluency_score",
        "@type": "Observation",
        "measures": { "@type": "Outcome", "name": "Reading fluency" }
      }
    ]
  },
  "hasFinding": {
    "@type": "Finding",
    "comparisonType": { "@id": "https://vocab.evidence-repository.org/association" },
    "compares": [ { "@id": "_:attendance" }, { "@id": "_:fluency_score" } ],
    "hasEffectEstimate": {
      "@type": "EffectEstimate",
      "pointEstimate": 0.42,
      "effectSizeMetric": { "@id": "https://vocab.evidence-repository.org/correlationR" }
    }
  }
}
```

</details>
<!-- /shape -->

Not yet settled: how to say which measure is the exposure.

## 6. Comparison reported without figures

A paper gives a comparison ("significantly higher in women") and none of the
underlying numbers.

- Write the shape for its type as usual.
- The Observations carry their Arm, Variable and TimePoint, and **no
  statistics**.
- This is for a comparison of Observations. An analysis layered on other
  results, such as an interaction, is written without figures only under
  the rule in "What gets structure".
- The result goes in the Finding's `description`, with the source sentence in
  `supportingText`. Numbers are never inferred from prose.

<!-- shape: 6-without-figures | Two Arms whose Observations carry no figures. A between-groups Finding compares them and holds the result in words. -->
![Two Arms whose Observations carry no figures. A between-groups Finding compares them and holds the result in words.](img/shapes/6-without-figures.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": [
    {
      "@type": "Arm",
      "name": "Programme",
      "hasObservation": {
        "@id": "_:programme",
        "@type": "Observation",
        "measures": { "@id": "_:fluency", "@type": "Outcome", "name": "Reading fluency" },
        "hasTimePoint": { "@id": "_:endline", "@type": "TimePoint", "name": "endline" }
      }
    },
    {
      "@type": "Arm",
      "name": "Control",
      "hasObservation": {
        "@id": "_:control",
        "@type": "Observation",
        "measures": { "@id": "_:fluency" },
        "hasTimePoint": { "@id": "_:endline" }
      }
    }
  ],
  "hasFinding": {
    "@type": "Finding",
    "comparisonType": { "@id": "https://vocab.evidence-repository.org/betweenGroups" },
    "compares": [ { "@id": "_:programme" }, { "@id": "_:control" } ],
    "comparator": { "@id": "_:control" },
    "description": "Pupils in the programme read more fluently than the control group at endline.",
    "supportingText": "Reading fluency was significantly higher in the programme group."
  }
}
```

</details>
<!-- /shape -->

## 7. Comparison against a benchmark

A prevalence against a national rate; a score against a pass mark; a mean
change against zero.

- One Observation and one `Benchmark`: a fixed value the study did not
  measure.
- The Finding compares the two, and the Benchmark is its `comparator`.
- The Benchmark says what the value is and where it came from: a `name`, the
  number in `comparatorValue`, and the source sentence in `supportingText`.
- No comparison type yet.
- **A group that was measured is not a Benchmark.** A historical control
  cohort with its own count, mean and spread is an Arm with an Observation,
  compared between groups. A single published figure used as a yardstick is
  a Benchmark.

<!-- shape: 7-against-benchmark | One Arm with one Observation, and a Benchmark. A Finding compares the two, and its comparator is the Benchmark. -->
![One Arm with one Observation, and a Benchmark. A Finding compares the two, and its comparator is the Benchmark.](img/shapes/7-against-benchmark.svg)

<details>
<summary>The same thing as JSON-LD</summary>

```json
{
  "@context": { "@vocab": "https://vocab.evidence-repository.org/" },
  "@type": "Investigation",
  "hasArm": {
    "@type": "Arm",
    "name": "Survey sample",
    "hasObservation": {
      "@id": "_:prevalence",
      "@type": "Observation",
      "measures": { "@type": "Outcome", "name": "Condition present" },
      "n": 400,
      "events": 60
    }
  },
  "hasFinding": {
    "@type": "Finding",
    "compares": [ { "@id": "_:prevalence" }, { "@id": "_:national_rate" } ],
    "comparator": {
      "@id": "_:national_rate",
      "@type": "Benchmark",
      "name": "National prevalence",
      "comparatorValue": 0.1,
      "supportingText": "compared with the national prevalence of 10%",
      "sourceLocation": "Methods"
    },
    "hasHypothesisTest": {
      "@type": "ZTest",
      "testStatistic": 3.33,
      "pValue": 0.001,
      "pValueComparator": { "@id": "https://vocab.evidence-repository.org/lessThan" }
    }
  }
}
```

</details>
<!-- /shape -->

## Not yet in the catalogue

These occur and have no shape. Until they do, write a Finding with a `name`
and `description` and no comparison type.

- **Comparisons across more than two changes**: an overall test across
  several arms' changes, contrasts between groups of arms, interactions.
  `scale-extension` has examples; they compare change Findings and are told
  apart only by name.
- **More than two periods**: staggered roll-out, event studies, interrupted
  time series.
- **Integrating findings** in mixed-methods studies, which set qualitative
  and quantitative Observations side by side.
- **Dose-response** across ordered arms.

## Adding a shape

1. Find at least one real paper that needs it.
2. Write the example.
3. State the rule here.
4. Add a comparison type if readers need to find results of this kind, and a
   check for it.
