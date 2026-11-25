# Proposal: Setting

Status: proposed, on branch `proposal/setting`.

## The problem

Context was nearly empty. It held `timePoint` and nothing else, so where a
study took place ended up in an Arm's free-text description or nowhere. This
is open question 12 in [observation-model.md](observation-model.md).

## The design

**`Setting` is a class,** with a `name` and a `description`. A Context points
to one with `hasSetting`. It is a class and not a string on the Context for
three reasons:

- **It is described once and reused.** The baseline and endline Contexts of a
  study point at the same Setting. As a string the text would be typed twice,
  and two spellings would read as two places.
- **Domain vocabularies have somewhere to attach.** A country code belongs to
  a Setting. On a Context it would sit beside the time point with nothing to
  say which it describes.
- **Records can be joined on it.** Two Contexts with the same Setting node
  are in the same place by statement, not by matching text.

A Context is stated for an Observation, and says only what it states. Nothing
is taken from another Context. Observations made in the same place at the
same time point to the same Context.

In a cluster trial the clusters are Settings. Schools are where the pupils
are, not what was studied, so two Arms that differ in which schools they are
in have Observations whose Contexts point at different Settings.

## What it was tested on

- `examples/scale-extension.jsonld`: the five Contexts the Observations share
  all point at one Setting, "Nigeria and Senegal".

## Still open

- **Who was studied still has no home.** That is for a proposal of its own.
- **Settings are not nested.** A school within a district within a country is
  three unrelated Settings.
- **One Setting per Context.**
- **Country** is common to every sector and has a standard code list. It is
  left to the Setting's name, or to a domain vocabulary, for now.
- **Per-round places in `scale-extension`** are still in Arm descriptions.
  The Contexts there are shared across rounds, so they can only point at the
  study's Setting. Giving each round its place would mean a Context per round
  and time point.
- **A place common to a whole study is repeated by reference.** Every Context
  points at the same Setting; there is no single statement of it for the
  study.
