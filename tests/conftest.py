import importlib.util
from pathlib import Path

import pytest
from rdflib import Graph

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
