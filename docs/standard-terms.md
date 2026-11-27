# Proposal: aligning name and description with standard terms

Status: proposed, on branch `proposal/name-alignment`.

## The question

The core defines its own `name` and `description`. Widely used properties
already mean the same things. Is there any benefit in having our own?

## The decision

Keep ours, and say which standard property each is a kind of.

| Ours | Is a sub-property of |
|------|----------------------|
| `evrepo:name` | `rdfs:label` |
| `evrepo:description` | `dcterms:description` |

- **We keep control of the wording.** The definition a coder or a reviewer
  reads is ours, written for people working with evidence, and they are not
  sent to the RDF Schema or Dublin Core documentation to find out what a name
  is.
- **We still align.** Anything stated with `evrepo:name` is also a label, and
  anything stated with `evrepo:description` is also a Dublin Core description.
  A consumer that applies sub-property inference sees both.
- **Nothing breaks.** The terms, their IRIs and every existing record stay as
  they are.

This is the approach schema.org took: `schema:name` is a sub-property of
`rdfs:label`.

## Alternatives considered

- **`dcterms:title` for name.** Its definition fits ("a name given to the
  resource"), and the taxonomy builder already writes it for concept schemes.
  But "title" reads as belonging to a publication, which is Dublin Core's
  heritage. For an Arm or a Variable, "name" or "label" is the natural word.
- **Using `rdfs:label` and `dcterms:description` directly.** Simplest, and
  visible to generic RDF tools without inference. Rejected because it gives up
  our own definitions, and because nobody loads these records into a generic
  ontology tool.
- **`schema:name` and `schema:description`.** Already mapped to the other
  candidates, but schema.org is not seen as an academic vocabulary by much of
  our audience, and we use it nowhere else.

## What it means for consumers

A reader that only looks for `rdfs:label` will not find a name unless the
sub-property link has been applied first. That is the same requirement the
ontology already places on consumers for `measures` under `concerns`.
