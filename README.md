# Evidence Repository Core Model

Namespace: `https://vocab.evidence-repository.org/` (prefix `evrepo`)

The core model is the domain-free structure that every sector vocabulary
(education, health, climate) plugs into: the kinds of thing an evidence record
contains and how they relate. Tools learn this structure once and can then
interpret any record, whatever the domain.

The model is written as an OWL ontology, but should be treated as a
*schematic ontology* where the primary aim is to provide an adequate schema
for the data rather than seeking to provide reasoning or other capabilities.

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
| `ontology/evrepo-core.ttl` | The core model (OWL, Turtle) |
| `shapes/evrepo-core-shapes.ttl` | SHACL shapes for version 2: validation, and what a form needs |
| `docs/` | The model explained, with open questions |
| `examples/` | Worked records, checked against the model by the tests |
| `migration/` | Version 1 fixtures and a script that rewrites them as version 2 |
| `tests/` | Checks run on every change |
| `CHANGELOG.md` | What changed in each version |

Not here yet:

- The version 1 SHACL shapes, which live in destiny-repository
  (`app/static/evrepo-core-shapes.ttl`). The version 2 shapes in `shapes/`
  were written fresh from the model and `docs/shapes.md` and have not been
  reconciled with them.
- A JSON-LD context. The taxonomy builder generates one today.
- A licence.
- A version IRI. The model declares `owl:versionInfo` only, until it is
  decided where released versions are published.

## The model

This branch carries the version 2 pre-release, the Observation-centred model.
An `Investigation` has `Arm`s; each Arm holds `Observation`s; a `Finding`
compares Observations and carries `EffectEstimate`s, which may record
`Adjustment`s. Coded values are wrapped in a `CodingAnnotation` that records
supporting text and status.

See [docs/observation-model.md](docs/observation-model.md) for the model, what
changed from version 1, and the questions still open. Version 2 is a clean
break; version 1 is on `main` and stays published for the records written
against it.

## Rules for changes

1. **Within a major version, never remove or redefine a term.** Add a term, or
   widen what an existing one applies to.
2. **A major version may remove terms, on the record.** Each removed term goes
   in `tests/removed-terms.txt` with what replaces it, and the earlier version
   stays published so records written for it keep their meaning.
3. **An IRI never changes meaning.** A removed term is never defined again. If
   the meaning has to change, use a new name. The tests enforce this.
4. **Every term needs a label**, and every term the model uses must be
   defined in it.
5. **Add a changelog entry.** A breaking change also needs a migration note
   and, where records exist, a way to convert them.
6. **Show it on a real record.** A structural change should come with an
   example in `examples/`.

## Running the checks

```bash
pip install -r requirements-dev.txt
```

```bash
pytest
```
