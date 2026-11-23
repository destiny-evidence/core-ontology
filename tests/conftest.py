from pathlib import Path

import pytest
from rdflib import Graph

ROOT = Path(__file__).parent.parent
NS = "https://vocab.evidence-repository.org/"


@pytest.fixture(scope="session")
def ontology() -> Graph:
    return Graph().parse(ROOT / "ontology" / "evrepo-core.ttl")
