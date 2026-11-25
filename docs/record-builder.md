# Proposal: core shapes and a record builder

Status: prototype, against the version 2 pre-release. Adds
`shapes/evrepo-core-shapes.ttl`, `tests/test_shapes.py` and `form/`. Changes
no term.

## What it is for

Someone with a paper in front of them should be able to produce a valid
version 2 record without writing JSON-LD. The form they use should not have to
be rewritten when the ontology or a domain vocabulary changes.

## How it works

One Turtle file does two jobs.

**It validates.** Shapes for every class; the comparison-type catalogue from
[shapes.md](shapes.md); and the rules that relate one node to another (the
reference is one of the things compared, a Finding concerns only what its
Observations measure, an Observation counts no more units than its Arm).
`tests/test_shapes.py` runs them with pyshacl.

**It describes a form.** Each property shape says what a form needs to draw
the field:

| In the shape | In the form |
|--------------|-------------|
| `sh:name`, `sh:description` | Label and help text |
| `sh:group`, `sh:order` | Section and position |
| `sh:minCount`, `sh:maxCount` | Required; one value or several |
| `sh:datatype`, `sh:in` | Text, number, yes/no, or a fixed list |
| `sh:class` with `dash:EnumSelectEditor` | A list of the concepts in a scheme, read from the ontology |
| `sh:class` with `dash:DetailsEditor` | A nested block: the value belongs to this node |
| `sh:class` with `dash:InstancesSelectEditor` | A pick list of nodes already in the record |

`form/index.html` reads the shapes and the ontology in the browser, draws the
form, validates on every change with the same shapes, and writes JSON-LD in
the style of `examples/`. Nothing is sent anywhere.

## The part SHACL does not give you

A record is a graph. An Arm owns its Observations, but two Observations are
comparable only because they point at the *same* Variable and Context, and a
Finding points at Observations that live under Arms. `sh:class` cannot tell
"edit this here" from "pick one that exists". The shapes say which with the
DASH editor hints, and the form works out the rest: a class that is picked but
never owned (Variable, Context, Intervention) is a shared thing, described
once at the top.

## Extending it

The shapes are open. A domain vocabulary adds a shapes file whose node shapes
target core classes, and its properties appear as fields and are validated.
The form's "Extend the form" tab shows this with an illustrative example.

## What was tried and set aside

[shacl-form](https://github.com/ULB-Darmstadt/shacl-form) 4.0.1, a generic
SHACL form component, was run against these shapes. It renders them, but:
picks show blank-node identifiers, not names; numbers display as `1.427e+01`;
it needs `sh:node` where these shapes use `sh:class`; and it lays the record
out as one tree, so the shared Variables and Contexts have no home. It remains
the option to revisit if maintaining a renderer becomes a burden.

## Found while building it

- **Numbers.** The ontology gives statistics the range `xsd:decimal`. A JSON
  number with a fraction is `xsd:double` in JSON-LD, and one without is
  `xsd:integer`. The shapes accept all three. A record that passes through
  JavaScript also turns `2.0` into `2`, so `did-cluster-trial` does not
  round-trip to an identical graph. To decide: say in the ontology that any
  numeric type is acceptable, or publish a context that types these terms and
  write them as strings.
- **No link from a record to its reference.** The core has no property for
  it. The form keeps the DOI beside the record and leaves the link to the
  repository.
- **Two validators, two readings.** pyshacl follows `rdfs:subClassOf` when it
  has the ontology; shacl-engine, used in the browser, does not, so the form
  adds each node's superclasses before validating. shacl-engine also reads
  only one `sh:sparql` per shape, so each SPARQL rule has a shape to itself.
  It also returns nothing for `$this p+ $this`, so the loop check on
  `subPopulationOf` is written as one step followed by `p*`.
- **`referenceObservation` is not limited to what is compared** by anything in
  SHACL Core. It needs SHACL-SPARQL, as do the two other cross-node rules.

## Not done

- Catalogue shapes 1, 7 and 8 have no SHACL of their own; the base rule covers
  them.
- The CodingAnnotation pattern. No example uses it, so there was nothing to
  test a shape against.
- Opening a saved record from a file, IRIs for nodes, and saving to the
  repository.
- `examples/scale-extension.jsonld` conforms but is not offered in the form:
  with 1,950 lines it shows that a form of nested blocks stops being usable
  well before a record of that size. An Arm by time-point grid is the likely
  answer.
- SHACL 1.2 UI was not consulted directly; the editor hints are DASH terms,
  which that draft builds on. Check the names before relying on them.
