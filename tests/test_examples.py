"""Every example must be expressible with the ontology as it stands."""

import pytest
from rdflib import RDF, RDFS, Graph, URIRef

from conftest import NS, ROOT
from test_ontology import core_terms, domain_classes

def with_superclasses(ontology: Graph, classes: set) -> set:
    """Version 1 records rely on subclassing (an ObservedResult is an Observation)."""
    return {parent for cls in classes for parent in ontology.transitive_objects(cls, RDFS.subClassOf)}


EXAMPLES = sorted((ROOT / "examples").glob("*.jsonld"))


@pytest.fixture(params=EXAMPLES, ids=lambda p: p.name)
def example(request: pytest.FixtureRequest) -> Graph:
    return Graph().parse(request.param, format="json-ld")


def test_example_uses_only_defined_terms(example: Graph, ontology: Graph) -> None:
    used = {
        str(term)
        for triple in example
        for term in triple[1:]
        if isinstance(term, URIRef) and str(term).startswith(NS)
    }
    assert used - core_terms(ontology) == set()


def test_example_respects_property_domains(example: Graph, ontology: Graph) -> None:
    for subject, prop, _ in example:
        allowed = domain_classes(ontology, prop)
        if allowed:
            types = with_superclasses(ontology, set(example.objects(subject, RDF.type)))
            assert types & allowed, f"{prop} used on {types or 'an untyped node'}"


def test_example_references_resolve(example: Graph) -> None:
    """Every node pointed at is described somewhere in the record."""
    from rdflib import BNode

    dangling = {o for _, _, o in example if isinstance(o, BNode) and (o, None, None) not in example}
    assert dangling == set()


def test_a_finding_compares_at_least_two_observations(example: Graph) -> None:
    """A Finding is a comparison. A result with nothing to compare is an
    Observation on its own. Version 1 Findings do not use `compares`."""
    compares = URIRef(NS + "compares")
    for finding in set(example.subjects(compares, None)):
        assert len(set(example.objects(finding, compares))) >= 2, finding


def test_a_finding_concerns_only_what_its_observations_do(example: Graph) -> None:
    """A Finding may say which Variables it is about, so it can be found by
    topic. It cannot name one that none of its Observations measures or
    concerns, so the statement cannot contradict them."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    for finding in set(example.subjects(ev("compares"), None)):
        stated = set(example.objects(finding, ev("concerns")))
        observed = {
            v
            for obs in example.objects(finding, ev("compares"))
            for prop in ("measures", "concerns")
            for v in example.objects(obs, ev(prop))
        }
        assert stated <= observed, finding


def test_no_observation_counts_more_units_than_its_arm(example: Graph) -> None:
    """An Arm's n is the units allocated to it; an Observation's n is the units
    that contributed to that measurement. The second cannot exceed the first."""
    has_obs, n = URIRef(NS + "hasObservation"), URIRef(NS + "n")
    for arm, obs in example.subject_objects(has_obs):
        for arm_n in example.objects(arm, n):
            for obs_n in example.objects(obs, n):
                assert float(obs_n) <= float(arm_n), (arm, obs)


def test_a_version_2_finding_states_no_context(example: Graph) -> None:
    """Finding stays in the domain of hasContext only so that version 1
    records remain valid. A Finding that compares Observations takes its
    Context from them; stating one on the Finding as well could contradict
    them, and a comparison often spans more than one Context."""
    compares, has_context = URIRef(NS + "compares"), URIRef(NS + "hasContext")
    for finding in set(example.subjects(compares, None)):
        assert (finding, has_context, None) not in example, finding


def test_difference_in_differences_uses_the_standard_encoding(example: Graph) -> None:
    """One way to write a difference in differences: the Finding compares the
    four Observations of two Arms at two times, and names the reference Arm's
    reference-time Observation. The sign is then
    (other arm: other time - reference time) - (reference arm: same)."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    for finding in example.subjects(ev("comparisonType"), ev("differenceInDifferences")):
        compared = set(example.objects(finding, ev("compares")))
        arms = {arm for obs in compared for arm in example.subjects(ev("hasObservation"), obs)}
        contexts = {ctx for obs in compared for ctx in example.objects(obs, ev("hasContext"))}
        references = set(example.objects(finding, ev("referenceObservation")))
        assert (len(compared), len(arms), len(contexts)) == (4, 2, 2), finding
        assert len(references) == 1 and references <= compared, finding
