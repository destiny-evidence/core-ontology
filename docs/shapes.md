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
| 4 | Difference in differences | `differenceInDifferences` | yes | `did-cluster-trial`, `scale-extension` (round vs round) |
| 5 | Association | `association` | yes | none yet |
| 6 | Comparison reported without figures | any | by its type | `scale-extension` (heard, by gender) |
| 7 | Comparison against a fixed value | none yet | by the base rule | `one-sample-test`, in the test-results proposal |

Two base rules apply to every Finding, typed or not:

- It compares at least two things.
- **If it names a `comparator`, it compares exactly two**: the comparator and
  one other. It then reads as "the other minus the comparator", with nothing
  left to convention. A Finding over more than two things has no comparator.

## 1. Result with no comparison

Prevalence, a descriptive statistic, a qualitative observation.

- One Arm, one Observation with its Context and the Variable it measures.
- **No Finding.** A Finding is a comparison.

## 2. Between groups

Treatment against control; exposed against unexposed; any groups compared at
the same time.

- One Arm per group, each with an Observation of the same Variable.
- The Finding compares Observations from at least two Arms.
- `comparator` names the Observation of the group compared against, and the
  Finding then compares exactly two Observations. Omit it for a test across
  several arms, which has no single comparator.
- **Subgroups are Arms.** Women against men within one sample is two Arms,
  not two Observations on one Arm.
- **More than two arms.** Write one Finding for each contrast the paper
  reports, usually each treatment against control. They share the control's
  Observation as their `comparator`, which also shows that the estimates are
  not independent. Write a single Finding across all the arms, with no
  comparator, only where the paper reports one, such as an overall test.
  See `examples/multi-arm-trial.jsonld`.

## 3. Change over time

Pre against post, with or without a control.

- **One Arm observed more than once**, with the time in each Observation's
  Context. Not one Arm per time point.
- The Finding compares two Observations of that one Arm.
- `comparator` names the earlier one.

## 4. Difference in differences

The change in one Arm compared with the change in another.

- Write each Arm's change as a change-over-time Finding (shape 3).
- The difference in differences is a Finding that compares those two
  Findings and names the comparator Arm's change with `comparator`.
- It never compares Observations directly.

The estimate then reads, with every step stated in the record, as

    (other Arm: later − earlier) − (comparator Arm: later − earlier)

**If the paper reports only the estimate**, the two change Findings carry no
figures. They are still written, because they are what says which
measurement is subtracted from which. The same goes for Observations the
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

Not yet settled: how to say which measure is the exposure.

## 6. Comparison reported without figures

A paper gives a comparison ("significantly higher in women") and none of the
underlying numbers.

- Write the shape for its type as usual.
- The Observations carry their Arm, Variable and Context, and **no
  statistics**.
- The result goes in the Finding's `description`, with the source sentence in
  `supportingText`. Numbers are never inferred from prose.

## 7. Comparison against a fixed value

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
