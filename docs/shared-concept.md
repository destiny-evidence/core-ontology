# Proposal: The link to a shared concept

Status: proposed, on branch `proposal/shared-concept`. Builds on
[desirable-direction.md](desirable-direction.md). Adds one term.

## Where this comes from

A Variable is the measure as one study used it. The ontology has always said
that a domain vocabulary links each study's Variable to a shared concept, and
that the link is where results are joined across studies. There was no
property for that link.

A Cochrane review's study data was converted into this model and back. The
review groups each study's outcome under one of its own outcomes, and each
study's treatment under one of its own interventions. The conversion had to
invent a property for both.

The example is `examples/shared-concepts.jsonld`.

## What is added

`sharedConcept`, from a Variable or a StudyFactor to a `skos:Concept`.

```json
{ "@type": "Outcome", "name": "Started oral prednisolone",
  "sharedConcept": { "@id": "review:outcome-treatment-failure" } }
```

It applies to a Variable, and to an Intervention or an Exposure. Those are
the things a study defines for itself that a review then groups. It may be
stated more than once, because a study's Variable may be a case of concepts
in several vocabularies.

The shapes check only that it points at an IRI. They cannot check the concept
exists, because the vocabulary it lives in is not part of the record.

## How a vocabulary uses it

A review, a project or a community keeps its concepts in its own vocabulary,
separate from the core. The pattern the core uses for its own schemes works
there too:

1. A concept scheme for each kind of concept.
2. A class for the scheme's concepts, a subclass of `skos:Concept`.
3. A property whose range is that class.

For outcomes, interventions and exposures, that property can be declared as a
sub-property of `sharedConcept`. A question asked through `sharedConcept` then
reaches every vocabulary's concepts, provided the reader applies
`rdfs:subPropertyOf`. Plain SHACL and plain SPARQL do not, so a record that
needs to be read without inference should state `sharedConcept` itself.

The other coded properties a vocabulary attaches, such as study design or
funding, are the vocabulary's own. They say where they attach by their
domain. The core adds nothing for them: its shapes are open, and a record
carrying them passes.

## Why it keeps a domain

`name`, `description`, `supportingText` and `sourceLocation` now apply to any
node. This does not. It says something particular: this node is the study's
own version of a thing that other studies have their own versions of. That
is true of a measure and of what sets an Arm apart. It is not true of an
Observation or a Finding.

## Still open

- **Whether it should reach further.** A Population or a Setting could point
  at a shared concept in the same way. The data that prompted this needed
  only outcomes and interventions; Exposure is included because it stands
  where an Intervention does.
- **How close the match is.** The link says "is a case of". It cannot say
  that a study's measure is only roughly the review's outcome.
- **Who made the link.** A coder and a review may group the same Variable
  differently. Both links can be stated, but nothing says whose each is.
