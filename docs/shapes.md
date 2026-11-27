# Shapes

The model allows the same study to be written down in more than one way.
This catalogue fixes one way for each kind of result we expect to see. Each
shape has a rule, an example, and, where it has a comparison type, a check
that runs on every example (`tests/test_examples.py`).

A record that does not match a shape is still a valid record. The catalogue
says what coders should produce and what readers can rely on.

Status: part of the proposal on `proposal/finding-description-and-type`. The
shapes are checked by tests today; they should become SHACL shapes when the
core shapes move into this repository.

## Catalogue

| # | Shape | Comparison type | Checked | Example |
|---|-------|-----------------|---------|---------|
| 1 | Result with no comparison | none: no Finding | by the base rule | `scale-extension` (women attending) |
| 2 | Between groups | `betweenGroups` | yes | `two-arm-trial` |
| 3 | Change over time | `changeOverTime` | yes | `scale-extension` (gain per round) |
| 4 | Difference in differences, changes reported | `differenceInDifferences` | yes | `scale-extension` (round vs round) |
| 5 | Difference in differences, estimate only | `differenceInDifferences` | yes | `did-cluster-trial` |
| 6 | Association | `association` | yes | none yet |
| 7 | Comparison reported without figures | any | by its type | `scale-extension` (heard, by gender) |
| 8 | Comparison against a fixed value | none yet | by the base rule | `one-sample-test`, in the test-results proposal |

The base rule applies to every Finding: it compares at least two things.

## 1. Result with no comparison

Prevalence, a descriptive statistic, a qualitative observation.

- One Arm, one Observation with its Context and the Variable it measures.
- **No Finding.** A Finding is a comparison.

## 2. Between groups

Treatment against control; exposed against unexposed; any groups compared at
the same time.

- One Arm per group, each with an Observation of the same Variable.
- The Finding compares Observations from at least two Arms.
- `comparator` names the Observation of the group compared against. Omit it when
  no group is the comparator, as in a test across several arms.
- **Subgroups are Arms.** Women against men within one sample is two Arms,
  not two Observations on one Arm.
- **More than two arms.** Write one Finding for each contrast the paper
  reports, usually each treatment against control. They share the control's
  Observation as their `comparator`, which also shows that the estimates are
  not independent. Write a single Finding across all the arms only where the
  paper reports one, such as a check of baseline balance or an overall test.
  See `examples/multi-arm-trial.jsonld`.

## 3. Change over time

Pre against post, with or without a control.

- **One Arm observed more than once**, with the time in each Observation's
  Context. Not one Arm per time point.
- The Finding compares Observations of that one Arm.
- `comparator` names the earlier one.

## 4 and 5. Difference in differences

The change in one Arm compared with the change in another. Two shapes, and a
rule for choosing between them:

**If the paper reports each Arm's change, nest (shape 4).** Write each change
as a change-over-time Finding (shape 3). The difference in differences is a
Finding that compares those two Findings and names the comparator Arm's
change with `comparator`.

**If the paper reports only the estimate, write it flat (shape 5).** One
Finding compares four Observations, two Arms at two times, and names the
comparator Arm's earlier Observation with `comparator`. Observations
the paper does not report are included without statistics.

Either way the estimate reads as

    (other Arm: later − earlier) − (comparator Arm: later − earlier)

The rule exists because nesting a paper that reports no within-arm changes
produces inner Findings with nothing in them, while flattening a paper that
does report them throws those results away.

## 6. Association

Correlation, or a regression of one measure on another, within one group.

- One Arm, with an Observation for each measure.
- The Finding compares Observations of at least two Variables.
- No comparator.

Not yet settled: how to say which measure is the exposure.

## 7. Comparison reported without figures

A paper gives a comparison ("significantly higher in women") and none of the
underlying numbers.

- Write the shape for its type as usual.
- The Observations carry their Arm, Variable and Context, and **no
  statistics**.
- The result goes in the Finding's `description`, with the source sentence in
  `supportingText`. Numbers are never inferred from prose.

## 8. Comparison against a fixed value

A prevalence against a benchmark; a mean change against zero.

- One Observation.
- The Finding's TestResult states the `comparatorValue`.
- The only case where a Finding compares a single thing.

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
