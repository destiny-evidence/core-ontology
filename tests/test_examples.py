"""Every example must be expressible with the ontology as it stands."""

import pytest
from rdflib import RDF, RDFS, Graph, URIRef

from conftest import NS, ROOT
from test_ontology import core_terms, domain_classes

def with_superclasses(ontology: Graph, classes: set) -> set:
    """An Outcome is a Variable; a typed coding annotation is a CodingAnnotation."""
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
    Observation on its own.

    The one exception is a one-sample test: a single Observation compared with
    a fixed value, which the TestResult must state as its referenceValue."""
    compares = URIRef(NS + "compares")
    for finding in set(example.subjects(compares, None)):
        compared = set(example.objects(finding, compares))
        against_fixed_value = any(
            (test, URIRef(NS + "referenceValue"), None) in example
            for test in example.objects(finding, URIRef(NS + "hasTestResult"))
        )
        assert len(compared) >= 2 or (len(compared) == 1 and against_fixed_value), finding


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
    that contributed to that measurement. The second cannot exceed the first,
    when both count the same unit of analysis."""
    has_obs, n, unit = URIRef(NS + "hasObservation"), URIRef(NS + "n"), URIRef(NS + "unitOfAnalysis")
    for arm, obs in example.subject_objects(has_obs):
        if example.value(arm, unit) != example.value(obs, unit):
            continue
        for arm_n in example.objects(arm, n):
            for obs_n in example.objects(obs, n):
                assert float(obs_n) <= float(arm_n), (arm, obs)


def test_populations_narrow_from_study_to_arm_to_observation(example: Graph) -> None:
    """Who a measurement rests on is stated by links, not by where a node
    sits. subPopulationOf never loops, and where an Arm and its Investigation,
    or an Observation and its Arm, both state a Population, the lower one is
    the same Population or part of it."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    part_of = lambda p: set(example.transitive_objects(p, ev("subPopulationOf")))  # noqa: E731
    for population in set(example.subjects(ev("subPopulationOf"), None)):
        assert all(population not in part_of(b) for b in part_of(population) - {population}), population
    for link in ("hasArm", "hasObservation"):
        for upper, lower in example.subject_objects(ev(link)):
            for broad in example.objects(upper, ev("hasPopulation")):
                for narrow in example.objects(lower, ev("hasPopulation")):
                    assert broad in part_of(narrow), (upper, lower)


# --- Shapes: one checked way to write each kind of comparison (docs/shapes.md) ---

EV = lambda name: URIRef(NS + name)  # noqa: E731


def _parts(g: Graph, finding) -> dict:
    compared = set(g.objects(finding, EV("compares")))
    observations = {c for c in compared if (c, RDF.type, EV("Observation")) in g}
    return {
        "compared": compared,
        "observations": observations,
        "findings": {c for c in compared if (c, RDF.type, EV("Finding")) in g},
        "arms": {a for o in observations for a in g.subjects(EV("hasObservation"), o)},
        "times": {t for o in observations for c in g.objects(o, EV("hasContext")) for t in g.objects(c, EV("timePoint"))},
        "outcomes": {c for o in observations for p in ("measures", "concerns") for c in g.objects(o, EV(p))},
        "reference_observations": set(g.objects(finding, EV("referenceObservation"))),
        "reference_findings": set(g.objects(finding, EV("referenceFinding"))),
    }


def _between_groups(g: Graph, f, p: dict) -> None:
    assert not p["findings"] and len(p["arms"]) >= 2, "compares Observations of different Arms"
    assert len(p["reference_observations"]) <= 1


def _change_over_time(g: Graph, f, p: dict) -> None:
    assert not p["findings"] and len(p["arms"]) == 1, "compares Observations of one Arm"
    assert len(p["times"]) >= 2, "at different times"
    assert len(p["reference_observations"]) == 1, "names the earlier Observation"


def _difference_in_differences(g: Graph, f, p: dict) -> None:
    if p["findings"]:  # nested: the two changes are reported results in their own right
        assert len(p["findings"]) == 2 and not p["observations"]
        for inner in p["findings"]:
            assert (inner, EV("comparisonType"), EV("changeOverTime")) in g
        assert len(p["reference_findings"]) == 1 and p["reference_findings"] <= p["findings"]
    else:  # flat: only the estimate is reported
        assert (len(p["observations"]), len(p["arms"]), len(p["times"])) == (4, 2, 2)
        assert len(p["reference_observations"]) == 1


def _association(g: Graph, f, p: dict) -> None:
    assert not p["findings"] and len(p["arms"]) == 1, "relates measures on one Arm"
    assert len(p["outcomes"]) >= 2 and not p["reference_observations"]


SHAPES = {
    "betweenGroups": _between_groups,
    "changeOverTime": _change_over_time,
    "differenceInDifferences": _difference_in_differences,
    "association": _association,
}


def test_typed_findings_follow_the_shape_for_their_type(example: Graph) -> None:
    for finding, kind in example.subject_objects(EV("comparisonType")):
        parts = _parts(example, finding)
        assert parts["reference_observations"] <= parts["observations"]
        SHAPES[str(kind)[len(NS):]](example, finding, parts)
