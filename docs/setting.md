# Proposal: TimePoint and Setting, in place of Context

Status: proposed, on branch `proposal/setting`.

## The problem

Context was meant to hold the population, setting and time of an Observation.
In practice it held a free-text `timePoint` and nothing else, so where a study
took place ended up in an Arm's description or nowhere. This is open question
12 in [observation-model.md](observation-model.md).

Adding a place to Context would have left a class that wraps two unrelated
things. Across the examples, four Contexts in five held only a time.

## The design

**There is no Context.** When and where are stated directly.

| Term | Holds |
|------|-------|
| `TimePoint` | When, relative to the study: baseline, week 8, a follow-up. Has a `name` and a `description` |
| `hasTimePoint` | Observation → TimePoint |
| `Setting` | Where: a country, region, institution or type of place. Has a `name` and a `description` |
| `hasSetting` | Investigation, Arm or Observation → Setting |

**A TimePoint is a node, not a string.** Every Observation made at baseline
points at the same TimePoint, in every Arm. Two Observations are at the same
time when they point at the same node. As text, "post-test" and "Post test"
counted as two times.

**A Setting is stated at the level it applies to.**

| `hasSetting` on | Says |
|-----------------|------|
| Investigation | Where the study took place |
| Arm | Where that group was, when it differs from or narrows the study's |
| Observation | Where that measurement was made, when it differs from its Arm's |

An Observation with no Setting of its own is read as made in its Arm's, and
an Arm with none in the study's. A place common to the whole study is said
once.

**There may be several Settings at any level.** A multi-centre trial took
place in each of its centres, and an observational study may draw on several
kinds of place. Several Settings mean all of them, not one of them. Those
stated on an Arm or an Observation are the whole of where it was, and stand
in place of those above it.

Use one Setting for each place the paper describes or reports on separately.
Forty hospitals the paper only counts are one Setting, "40 hospitals in six
countries", not forty.

In a cluster trial the clusters are Settings. Schools are where the pupils
are, not what was studied, so two Arms in different schools point at
different Settings.

Setting is a class and not a string so that it is described once and reused,
so that domain vocabularies have somewhere to attach a country code, and so
that records can be joined on it by statement and not by matching text.

## What is removed

- **`Context` and `hasContext`.** Both were released in version 1, where a
  Context belonged to a Finding. They are recorded in
  `tests/removed-terms.txt`, so their IRIs keep the meaning version 1 gave
  them.
- **`timePoint`,** the free-text property. Its content is a TimePoint's name.
- **`informedBy`,** which pointed an Adjustment at the Context that supplied
  the characteristic adjusted for. The population proposal brings it back,
  pointing at a Population.

This departs from the hackathon model, in which Context is a named entity.

## What it costs

- **"The same circumstances" is no longer one pointer.** Two Observations
  share a time and a place by sharing two nodes.
- **Version 1 records with a non-empty Context cannot be converted
  mechanically.** Whether a property that a domain vocabulary put on a
  Context describes who was studied or where is for that vocabulary to say.
  `migration/v1_to_v2.py` stops on one and says so.
- **Domain vocabularies that attach properties to Context have to move
  them** to Setting, and to Population once that exists.

## What it was tested on

- `examples/scale-extension.jsonld`: the study's Setting is "Nigeria and
  Senegal". Each round and each diagnostic sample was in one country, so its
  Arm points at "Nigeria" or "Senegal". That place had been in the Arm's
  description. Five TimePoints are shared across the Arms.
- Every other example and every snippet in [shapes.md](shapes.md) states its
  time points as TimePoints.
- A change over time between two Observations at the same TimePoint is
  rejected.

## Still open

- **A TimePoint does not say its order.** Whether "week 8" follows "week 0"
  is read from the names. It is not recorded, because it would be inferred
  and not reported. The one place order is stated is a Finding's
  `comparator`, which names the earlier of two Observations.
- **An Observation's Setting is found by a rule, not a link.** A reader has
  to know to look at the Arm and then the study.
- **Nothing checks that an Arm's Setting is within the study's.** Settings
  are not nested: a school within a district within a country is three
  unrelated Settings.
- **A TimePoint may be a period,** such as "during the project". The name is
  kept because most are points.
- **Who was studied still has no home.** That is for a proposal of its own.
- **Country** is common to every sector and has a standard code list. It is
  left to the Setting's name, or to a domain vocabulary, for now.
