import importlib.util
from pathlib import Path

import pytest
from rdflib import RDF, RDFS, Graph

ROOT = Path(__file__).parent.parent
NS = "https://vocab.evidence-repository.org/"

_spec = importlib.util.spec_from_file_location("build_shape_figures", ROOT / "docs" / "build_shape_figures.py")
shape_figures = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(shape_figures)


def example_sources() -> list:
    """(name, JSON-LD text) for every example: the files in examples/, and the
    snippet shown for each shape in docs/shapes.md."""
    files = [(path.name, path.read_text()) for path in sorted((ROOT / "examples").glob("*.jsonld"))]
    return files + [(f"shapes.md: {name}", text) for name, text in shape_figures.snippets().items()]


@pytest.fixture(scope="session")
def ontology() -> Graph:
    return Graph().parse(ROOT / "ontology" / "evrepo-core.ttl")


def with_inferred_types(record: Graph, ontology: Graph) -> Graph:
    """The record, with every node also typed as each class its stated type
    is a kind of. A record states the most specific type only, so a check
    that asks for Observations must be told a ContinuousObservation is one."""
    inferred = Graph()
    for triple in record:
        inferred.add(triple)
    for node, cls in record.subject_objects(RDF.type):
        for parent in ontology.transitive_objects(cls, RDFS.subClassOf):
            inferred.add((node, RDF.type, parent))
    return inferred
