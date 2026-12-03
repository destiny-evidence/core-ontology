# Proposal: notReported

Status: proposed, on branch `proposal/not-reported`. Builds on
[study-level-observations.md](study-level-observations.md). Adds one term.
Independent of [notes](https://github.com/destiny-evidence/core-ontology/tree/proposal/extraction-notes).

## The problem

A missing value has two possible meanings and a record cannot tell them
apart: the paper does not give it, or it has not been coded.

It matters most for Observations. A paper says a group was measured and
gives no number, or gives a mean and no standard deviation. The record then
holds an Observation with nothing in it, or with a gap, and a reader who
wants the SD does not know whether to go back to the paper or to write to
the authors.

## The design

**`notReported` names the properties the paper gives no value for.**

```json
{ "@type": "Observation", "mean": 14.2, "notReported": "sd" }
```

```json
{ "@type": "Observation", "notReported": ["n", "mean", "sd"] }
```

It is a claim by the coder, like every other value in a record: the paper
does not report this. It can be wrong in the way a transcribed mean can be
wrong.

**Leaving a property out says nothing.** A record cannot show that it is
finished, so absence is not read as "not reported" or as "not coded". There
are two things a record can say about a value: what it is, or that the paper
does not give it.

**It applies to anything.** An Arm with no count, a Finding with no
estimate, a test with no statistic. `notReported` has no domain.

**Its values are properties, not text.** In JSON-LD the context declares
`"notReported": { "@type": "@vocab" }` so that `"sd"` is read as the term.

**Two rules, in the shapes.**

- What `notReported` names is a property.
- A node does not give a value for a property it says is not reported.

**This is the status from the CodingAnnotation pattern without the wrapper.**
That pattern wraps each coded value in a node that carries a status, one of
which is "not reported". Wrapping every statistic would multiply nodes, as
the reverted Statistic experiment did. Here the node count does not change.

## What it was tested on

- `examples/did-cluster-trial.jsonld`: the two endline Observations say the
  mean is not reported. Piper et al. print the estimates and not the endline
  means.
- `examples/scale-extension.jsonld`: the two Observations the paper compares
  without figures say `events` and `n` are not reported.
- A mean with no SD, an Arm with no count and a Finding with no estimate are
  accepted. A mean that is both given and not reported is rejected, and so
  is `notReported` naming a class.

**Solheim et al. (2018), which prompted this, mostly does not fit.** Its
coded record has 65 Observations with no figures. The coder's remarks on 50
of them say the value is drawn in a figure and not printed. Only the other
15 are "not reported" in the plain sense. See the first open item.

## Still open

- **Drawn but not printed.** A value shown only in a chart is reported, and
  cannot be transcribed. Calling it not reported is false; leaving it blank
  loses that it could be read off the figure. This proposal does not cover
  it. In the one paper checked it is the larger case.
- **Which figures to name for an Observation with none.** "Mean not
  reported" assumes the measure was continuous. With the dichotomous and
  continuous kinds of Observation the answer follows from the type. Without
  them the coder chooses.
- **Nothing checks that the property belongs on the node.** An Observation
  can say `comparatorValue` is not reported.
- **When to say it.** Every absent property could be listed. The intent is
  to say it where a reader would expect the figure: a count, the central
  statistic, a spread, the estimate. That is guidance, not a rule.
- **"Not applicable" is left out.** The CodingAnnotation pattern has it. No
  use for it on statistics has come up.
- **A negative is slower to check than a value.** A reviewer confirms a mean
  by looking at one table and confirms "not reported" by reading the paper.
