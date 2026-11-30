# Proposal: core shapes

Status: proposed, on branch `proposal/core-shapes` against the version 2
pre-release. Adds `shapes/evrepo-core-shapes.ttl` and `tests/test_shapes.py`.
Changes no term.

## What it is for

The README has said since the start that the SHACL shapes should be versioned
with the ontology. The version 1 shapes live in destiny-repository. These are
the version 2 shapes, written fresh from the ontology and
[shapes.md](shapes.md).

## What the file does

One Turtle file does two jobs.

**It validates.** Shapes for every class; the comparison-type catalogue from
[shapes.md](shapes.md), shapes 2 to 6; and the rules that relate one node to
another (the comparator is one of the things compared, a Finding concerns only
what its Observations measure, an Observation counts no more units than its
Arm, a Benchmark is the comparator of the Finding that compares it).
`tests/test_shapes.py` runs them with pyshacl: every example conforms, and
seventeen deliberate mistakes are rejected.

**It describes a form.** Each property shape says what a form needs to draw
the field:

| In the shape | In a form |
|--------------|-----------|
| `sh:name`, `sh:description` | Label and help text |
| `sh:group`, `sh:order` | Section and position |
| `sh:minCount`, `sh:maxCount` | Required; one value or several |
| `sh:datatype`, `sh:in` | Text, number, yes/no, or a fixed list |
| `sh:class` with `dash:EnumSelectEditor` | A list of the concepts in a scheme, read from the ontology |
| `sh:class` with `dash:DetailsEditor` | A nested block: the value belongs to this node |
| `sh:class` with `dash:InstancesSelectEditor` | A pick list of nodes already in the record |

A record is a graph: an Arm owns its Observations, but two Observations are
comparable only because they point at the same Variable and Context.
`sh:class` cannot tell "edit this here" from "pick one that exists", so the
shapes say which with the DASH editor hints.

The shapes are open, not closed, so a domain vocabulary can add a shapes file
whose node shapes target core classes.

## One change to an existing check

A change-over-time Finding used to need Observations in two distinct Context
nodes. It now needs two distinct `timePoint` values. Every example passes either way. Counting nodes
stops working as soon as a Context holds anything besides a time, because two
Contexts that differ in something else would pass as two times. The cost:
`timePoint` is free text, so "post-test" and "Post test" count as two.

## Found while writing them

- **Numbers.** The ontology gives statistics the range `xsd:decimal`. A JSON
  number with a fraction is `xsd:double` in JSON-LD, and one without is
  `xsd:integer`. The shapes accept all three. To decide: say in the ontology
  that any numeric type is acceptable, or publish a context that types these
  terms and write them as strings.
- **Two validators, two readings.** pyshacl follows `rdfs:subClassOf` when the
  ontology is validated with the record. shacl-engine, the usual choice in a
  browser, does not, and reads only one `sh:sparql` per shape, so each SPARQL
  rule has a shape to itself.
- **`comparator` is not limited to what is compared** by anything in
  SHACL Core. It needs SHACL-SPARQL, as do the two other cross-node rules.

## Not done

- Catalogue shapes 1, 7 and 8 have no SHACL of their own; the base rule covers
  them.
- The CodingAnnotation pattern. No example uses it, so there was nothing to
  test a shape against.
- The version 1 shapes in destiny-repository were not consulted.
- SHACL 1.2 UI was not consulted directly; the editor hints are DASH terms,
  which that draft builds on. Check the names before relying on them.
