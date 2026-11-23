# Evidence Repository Core Ontology

Namespace: `https://vocab.evidence-repository.org/` (prefix `evrepo`)

The core ontology is the domain-free structure that every sector vocabulary
(education, health, climate) plugs into: the kinds of thing an evidence record
contains and how they relate. Tools learn this structure once and can then
interpret any record, whatever the domain.

Domain content, such as outcome and intervention taxonomies, does not belong
here. It lives in the sector vocabularies managed in the
[taxonomy builder](https://github.com/destiny-evidence/taxonomy-builder), which
build on this core.

## Why it has its own repository

The core has to move more slowly than the vocabularies that depend on it, and
every change needs review. Changes here go through pull requests and are
released as numbered versions; consumers pin a version.

## Contents

| Path | What it is |
|------|------------|
| `ontology/evrepo-core.ttl` | The ontology (OWL, Turtle) |
| `docs/` | The model explained, with open questions |
| `examples/` | Worked records, checked against the ontology by the tests |
| `tests/` | Checks run on every change |
| `CHANGELOG.md` | What changed in each version |

Not here yet:

- The SHACL shapes, which currently live in destiny-repository
  (`app/static/evrepo-core-shapes.ttl`). They should be versioned with the
  ontology.
- A JSON-LD context. The taxonomy builder generates one today.
- A licence.
- A version IRI. The ontology declares `owl:versionInfo` only, until it is
  decided where released versions are published.

## The model

This branch carries the version 2 pre-release, which adds the
Observation-centred model alongside version 1. An `Investigation` has `Arm`s;
each Arm holds `Observation`s, each in a `Context`; a `Finding` compares
Observations and carries `EffectEstimate`s, which may record `Adjustment`s.
Coded values are wrapped in a `CodingAnnotation` that records supporting text,
coder and status.

See [docs/observation-model.md](docs/observation-model.md) for the model, how
it relates to version 1, and the questions still open. Version 1 is on `main`.

## Rules for changes

1. **Never remove or redefine a released term.** Records already in the
   repository must stay readable. Mark the term `owl:deprecated` and say what
   replaces it. `tests/released-terms.txt` lists every released term and the
   tests fail if one disappears.
2. **Prefer widening to moving.** Add a class to a property's domain; do not
   take one away.
3. **Every term needs a label**, and every term the ontology uses must be
   defined in it.
4. **Add a changelog entry** and, for a new term, add it to
   `tests/released-terms.txt` when the version is released.
5. **Show it on a real record.** A structural change should come with an
   example in `examples/`.

## Running the checks

```bash
pip install -r requirements-dev.txt
```

```bash
pytest
```
