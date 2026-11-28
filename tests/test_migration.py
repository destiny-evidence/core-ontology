"""Version 1 records, rewritten by the migration script, must be valid version 2."""

import importlib.util
import inspect
import json

import pytest
from rdflib import Graph, URIRef

import test_examples
from conftest import NS, ROOT

V1_RECORDS = sorted((ROOT / "migration").glob("v1-*.jsonld"))
CHECKS = [
    fn for name, fn in inspect.getmembers(test_examples, inspect.isfunction)
    if name.startswith("test_") and "example" in inspect.signature(fn).parameters
]


def load_converter():
    spec = importlib.util.spec_from_file_location("v1_to_v2", ROOT / "migration" / "v1_to_v2.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.convert


@pytest.fixture(params=V1_RECORDS, ids=lambda p: p.name)
def migrated(request: pytest.FixtureRequest) -> Graph:
    converted = load_converter()(json.loads(request.param.read_text()))
    return Graph().parse(data=json.dumps(converted), format="json-ld")


def test_version_1_fixtures_are_not_valid_version_2(ontology: Graph) -> None:
    """Guards the fixtures: if they passed as they are, the test below would prove nothing."""
    for path in V1_RECORDS:
        graph = Graph().parse(path, format="json-ld")
        with pytest.raises(AssertionError):
            test_examples.test_example_uses_only_defined_terms(graph, ontology)


@pytest.mark.parametrize("check", CHECKS, ids=lambda fn: fn.__name__)
def test_migrated_record_passes_every_example_check(migrated: Graph, ontology: Graph, check) -> None:
    check(migrated, ontology) if "ontology" in inspect.signature(check).parameters else check(migrated)


def test_migration_keeps_the_numbers_and_the_direction(migrated: Graph) -> None:
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    finding = next(migrated.subjects(ev("comparator"), None))
    comparator = next(migrated.objects(finding, ev("comparator")))
    other = next(o for o in migrated.objects(finding, ev("compares")) if o != comparator)
    estimate = next(migrated.objects(finding, ev("hasEffectEstimate")))
    difference = float(next(migrated.objects(other, ev("mean")))) - float(next(migrated.objects(comparator, ev("mean"))))
    assert difference == pytest.approx(float(next(migrated.objects(estimate, ev("pointEstimate")))), abs=0.01)
