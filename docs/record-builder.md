# Proposal: a record builder

Status: prototype, on branch `proposal/record-builder-form`. Builds on
[core-shapes.md](core-shapes.md). Adds `form/`. Changes no term and no shape.

## What it is for

Someone with a paper in front of them should be able to produce a valid
version 2 record without writing JSON-LD. The form they use should not have to
be rewritten when the ontology or a domain vocabulary changes.

## How it works

`form/index.html` reads `shapes/evrepo-core-shapes.ttl` and the ontology in
the browser, draws a field for every named property shape, validates on every
change with the same shapes, and writes JSON-LD in the style of `examples/`.
Nothing is sent anywhere. [core-shapes.md](core-shapes.md) lists what the
form reads from each property shape.

Nothing about the model is written into the form except five starting
skeletons, one for each kind of result in [shapes.md](shapes.md). A class
that is picked but never owned (Variable, Context, Intervention) is treated
as a shared thing and described once at the top. A change to the shapes
changes the form with no change to its code.

## Extending it

A domain vocabulary adds a shapes file whose node shapes target core classes,
and its properties appear as fields and are validated. The "Extend the form"
tab shows this with an illustrative example.

## What was tried and set aside

[shacl-form](https://github.com/ULB-Darmstadt/shacl-form) 4.0.1, a generic
SHACL form component, was run against these shapes. It renders them, but:
picks show blank-node identifiers, not names; numbers display as `1.427e+01`;
it needs `sh:node` where these shapes use `sh:class`; and it lays the record
out as one tree, so the shared Variables and Contexts have no home. It remains
the option to revisit if maintaining a renderer becomes a burden.

## Found while building it

- **No link from a record to its reference.** The core has no property for
  it. The form keeps the DOI beside the record and leaves the link to the
  repository.
- **Numbers do not round-trip.** A record that passes through JavaScript turns
  `2.0` into `2`, which JSON-LD reads as an integer, so `did-cluster-trial`
  does not come back as an identical graph.
- **The browser validator needs help.** shacl-engine does not follow
  `rdfs:subClassOf`, so the form adds each node's superclasses before
  validating. It also returns nothing for a SPARQL path from a node back to
  itself written as `$this p+ $this`.

## Not done

- Opening a saved record from a file, IRIs for nodes, and saving to the
  repository.
- `examples/scale-extension.jsonld` conforms but is not offered in the form:
  with 1,950 lines it shows that a form of nested blocks stops being usable
  well before a record of that size. An Arm by time-point grid is the likely
  answer.
- The bundled script is 1.7 MB, most of it the SPARQL engine, and is built,
  not committed.
