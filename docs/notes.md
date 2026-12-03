# Proposal: Notes

Status: proposed, on branch `proposal/extraction-notes`. Builds on
[study-level-observations.md](study-level-observations.md). Adds two terms.

## The problem

A coder often has something to say about a record that is not part of what
the paper reports.

- The paper contradicts itself: the abstract and Table 2 give different
  sample sizes.
- A figure was read off a chart.
- The model had nowhere to put something.
- Two readings were possible and one was chosen.

Until now these went in a `_gap` key that the examples made up. The JSON-LD
context mapped it to nothing, so a record read as a graph lost every one of
them. A reviewer checking a record against its paper has the same need and
had nowhere to write at all.

## The design

**A `Note` is a remark about one part of a record.** `hasNote` attaches it,
and anything may carry one or several: the study, an Arm, an Observation, a
Variable, a Finding, an estimate.

| On a Note | Holds |
|-----------|-------|
| `description` | The remark, in the writer's own words. Required. |
| `supportingText` | The passage from the paper it is about |
| `sourceLocation` | Where in the paper: Table 2, page 14 |
| `codedBy` | Who wrote it |

```json
{
  "@type": "Observation",
  "n": 53, "events": 22,
  "hasNote": {
    "@type": "Note",
    "description": "The paper prints 43%. 22 of 53 is 41.5%.",
    "sourceLocation": "Table 2"
  }
}
```

**`hasNote` has no domain.** Listing every class would have to be kept up to
date for no gain. The shapes check whatever uses it: the thing pointed at is
a Note, and a Note has one description.

**There is one kind of Note.** Kinds were considered: a contradiction in the
source, something with no home in the model, a judgement call. They carry
the same things and differ only in a label that coders would apply
unevenly. If real notes fall into clear kinds, a kind can be added without
breaking a record.

**A reviewer's remark is a Note too.** `codedBy` says who wrote it.

**A Note is not a validation message.** A Note is written by a person or an
agent and is part of the record. A warning is worked out by a validator from
the record and the shapes, and changes when the shapes do. Storing warnings
as Notes would store something inferred, and would hide who said what. The
two meet by position: a Note that explains a warning sits on the node the
warning is about. A Note does not switch a warning off.

## What it was tested on

- `examples/scale-extension.jsonld`: its 19 `_gap` keys are now Notes, on
  Observations, estimates, Findings, a Population, a Setting, an Intervention
  and an Outcome.
- Notes on a study, an Arm, an Intervention, an Observation, its Variable
  and a Finding are accepted, with two on one node.
- A Note with no description is rejected. So is `hasNote` pointing at
  something that is not a Note.

## Still open

- **How often the model had no home for something is not a count.** With one
  kind of Note it has to be read. That was the cost accepted for not asking
  coders to classify.
- **A Note is about a node, not about one value on it.** "The SD looks like
  a standard error" is attached to the Observation, and the text has to say
  which figure.
- **Nothing ties a Note to the version of the model it was written against.**
  "No property holds this" stops being true when one is added.
- **No form field.** The shapes validate Notes on anything, but only the Note
  itself has editor hints. A record builder would need a notes field on
  every form.
- **The CodingAnnotation pattern also carries `supportingText` and
  `codedBy`.** It records how one coded value was arrived at. No example
  uses it, and how the two relate has not been worked out.
