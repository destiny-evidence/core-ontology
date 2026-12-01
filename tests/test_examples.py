"""Every example must be expressible with the ontology as it stands."""

import json

import pytest
from rdflib import RDF, RDFS, Graph, URIRef

from conftest import NS, example_sources
from test_ontology import core_terms, domain_classes

def with_superclasses(ontology: Graph, classes: set) -> set:
    """An Outcome is a Variable; a typed coding annotation is a CodingAnnotation."""
    return {parent for cls in classes for parent in ontology.transitive_objects(cls, RDFS.subClassOf)}


EXAMPLES = example_sources()


@pytest.fixture(params=EXAMPLES, ids=lambda source: source[0])
def example(request: pytest.FixtureRequest) -> Graph:
    return Graph().parse(data=request.param[1], format="json-ld")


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


def test_a_finding_compares_at_least_two_things(example: Graph) -> None:
    """A Finding is a comparison. A result with nothing to compare is an
    Observation on its own."""
    compares = URIRef(NS + "compares")
    for finding in set(example.subjects(compares, None)):
        assert len(set(example.objects(finding, compares))) >= 2, finding


def test_a_benchmark_is_what_one_observation_is_compared_against(example: Graph) -> None:
    """A Benchmark is a fixed value the study did not measure. A Finding sets
    one Observation against it, and it is the Finding's comparator."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    for benchmark in set(example.subjects(RDF.type, ev("Benchmark"))):
        findings = set(example.subjects(ev("compares"), benchmark))
        assert findings, "a Benchmark belongs to a Finding"
        for finding in findings:
            assert (finding, ev("comparator"), benchmark) in example
            others = set(example.objects(finding, ev("compares"))) - {benchmark}
            assert len(others) == 1 and (others.pop(), RDF.type, ev("Observation")) in example
            assert (finding, ev("comparisonType"), None) not in example, "no comparison type covers a Benchmark yet"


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
    """An Arm's n, or a study's, is the most units it had; an Observation's n is the units
    that measurement rests on. A record where the second exceeds the first
    has mis-stated one of them, provided both count the same unit of analysis.
    This is a sanity check on the counts, not a measure of attrition."""
    has_obs, n, unit = URIRef(NS + "hasObservation"), URIRef(NS + "n"), URIRef(NS + "unitOfAnalysis")
    for arm, obs in example.subject_objects(has_obs):
        if example.value(arm, unit) != example.value(obs, unit):
            continue
        for arm_n in example.objects(arm, n):
            for obs_n in example.objects(obs, n):
                assert float(obs_n) <= float(arm_n), (arm, obs)


def test_a_study_with_observations_of_its_own_still_has_its_arms(example: Graph) -> None:
    """Observations on the Investigation are for results across its Arms. A
    study with one group keeps that group as an Arm, so there is one way to
    write it."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    for investigation in set(example.subjects(RDF.type, ev("Investigation"))):
        if (investigation, ev("hasObservation"), None) in example:
            assert (investigation, ev("hasArm"), None) in example, "no Arm beside the study's own Observations"


def test_populations_are_linked_not_implied_by_position(example: Graph) -> None:
    """subPopulationOf never loops. An Arm's Population is the study's or part
    of it, where both are stated. An Observation's Population may be anything
    the paper measured, except a group that belongs to a different Arm."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    part_of = lambda p: set(example.transitive_objects(p, ev("subPopulationOf")))  # noqa: E731
    stated = lambda node: set(example.objects(node, ev("hasPopulation")))  # noqa: E731
    for population in set(example.subjects(ev("subPopulationOf"), None)):
        assert all(population not in part_of(b) for b in part_of(population) - {population}), population
    for study, arm in example.subject_objects(ev("hasArm")):
        for narrow in stated(arm):
            assert all(broad in part_of(narrow) for broad in stated(study)), arm
        others = {p for other in example.objects(study, ev("hasArm")) if other != arm for p in stated(other)}
        for observation in example.objects(arm, ev("hasObservation")):
            for measured in stated(observation):
                inside = part_of(measured)
                assert inside & stated(arm) or not inside & (others - stated(study)), observation


def test_no_variable_is_both_an_outcome_and_a_characteristic(example: Graph) -> None:
    """A Characteristic describes who was studied and is not an outcome. A
    baseline score is an Observation of the Outcome, taken earlier."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    both = set(example.subjects(RDF.type, ev("Outcome"))) & set(example.subjects(RDF.type, ev("Characteristic")))
    assert both == set()


# --- Shapes: one checked way to write each kind of comparison (docs/shapes.md) ---

EV = lambda name: URIRef(NS + name)  # noqa: E731


def _group(g: Graph, observation):
    """Who an Observation rests on: its own Population where it states one,
    otherwise the Arm, or the Investigation, it belongs to."""
    return g.value(observation, EV("hasPopulation")) or g.value(None, EV("hasObservation"), observation)


def _parts(g: Graph, finding) -> dict:
    compared = set(g.objects(finding, EV("compares")))
    observations = {c for c in compared if (c, RDF.type, EV("Observation")) in g}
    return {
        "compared": compared,
        "observations": observations,
        "findings": {c for c in compared if (c, RDF.type, EV("Finding")) in g},
        "owners": {a for o in observations for a in g.subjects(EV("hasObservation"), o)},  # an Arm, or the study
        "populations": {p for o in observations for p in g.objects(o, EV("hasPopulation"))},
        "groups": {_group(g, o) for o in observations},
        "times": {t for o in observations for t in g.objects(o, EV("hasTimePoint"))},
        "outcomes": {c for o in observations for p in ("measures", "concerns") for c in g.objects(o, EV(p))},
        "comparators": set(g.objects(finding, EV("comparator"))),
    }


def _between_groups(g: Graph, f, p: dict) -> None:
    assert not p["findings"] and len(p["groups"]) >= 2, "compares Observations of different groups"
    assert len(p["times"]) <= 1, "at the same time, where a time is stated"


def _change_over_time(g: Graph, f, p: dict) -> None:
    assert not p["findings"] and len(p["owners"]) == 1, "compares Observations of one Arm, or of the study"
    assert len(p["populations"]) <= 1, "and of one group within it"
    assert len(p["times"]) >= 2, "at different times"
    if len(p["observations"]) == 2:
        assert len(p["comparators"]) == 1, "a change between two times names the earlier Observation"


def _difference_in_differences(g: Graph, f, p: dict) -> None:
    assert len(p["findings"]) == 2 and not p["observations"], "compares two changes, never Observations directly"
    for inner in p["findings"]:
        assert (inner, EV("comparisonType"), EV("changeOverTime")) in g
        assert len(_parts(g, inner)["observations"]) == 2, "each change is between two times"
    groups = [frozenset(_parts(g, inner)["groups"]) for inner in p["findings"]]
    assert groups[0] != groups[1], "the two changes are in different groups"
    times = [frozenset(_parts(g, inner)["times"]) for inner in p["findings"]]
    assert times[0] == times[1], "the two changes are over the same two times"
    starts = {t for inner in p["findings"] for c in g.objects(inner, EV("comparator")) for t in g.objects(c, EV("hasTimePoint"))}
    assert len(starts) == 1, "and both start from the same time"
    assert len(p["comparators"]) == 1, "names the comparator group's change"


def _association(g: Graph, f, p: dict) -> None:
    assert not p["findings"] and len(p["owners"]) == 1, "relates measures on one Arm, or on the study"
    assert len(p["populations"]) <= 1, "and on one group within it"
    assert len(p["outcomes"]) >= 2 and not p["comparators"]


SHAPES = {
    "betweenGroups": _between_groups,
    "changeOverTime": _change_over_time,
    "differenceInDifferences": _difference_in_differences,
    "association": _association,
}


def test_a_comparator_makes_a_finding_a_comparison_of_two(example: Graph) -> None:
    """With a comparator a Finding reads as 'the other minus the comparator', so there is exactly one other."""
    for finding in set(example.subjects(EV("comparator"), None)):
        parts = _parts(example, finding)
        assert len(parts["comparators"]) == 1 and parts["comparators"] <= parts["compared"]
        assert len(parts["compared"]) == 2, f"{example.value(finding, EV('name'))} has a comparator and compares more than two"


def _reports_a_number(g: Graph, finding) -> bool:
    """An effect estimate with a value, or a test with a statistic. A p-value alone is not enough."""
    for estimate in g.objects(finding, EV("hasEffectEstimate")):
        if (estimate, EV("pointEstimate"), None) in g:
            return True
    tests = set(g.objects(finding, EV("hasHypothesisTest")))
    tests |= {t for e in g.objects(finding, EV("hasEffectEstimate")) for t in g.objects(e, EV("hasHypothesisTest"))}
    return any((test, EV("testStatistic"), None) in g for test in tests)


def _says_nothing(g: Graph, finding) -> bool:
    """A Finding that carries no result of its own: it is there only to be compared."""
    return not any((finding, EV(p), None) in g for p in ("hasEffectEstimate", "hasHypothesisTest", "description"))


def no_scaffolding_without_a_number(g: Graph) -> None:
    """A Finding with nothing in it exists only so another Finding has
    something to compare. That is worth writing when the Finding above it
    reports a number a synthesis can use, and not for a bare p-value or a
    sentence."""
    for outer, inner in g.subject_objects(EV("compares")):
        if (inner, RDF.type, EV("Finding")) in g and _says_nothing(g, inner):
            assert _reports_a_number(g, outer), (
                f"'{g.value(outer, EV('name')) or outer}' compares a Finding that says nothing, and reports no number itself")


def test_no_scaffolding_under_a_result_without_a_number(example: Graph) -> None:
    no_scaffolding_without_a_number(example)


def test_an_interaction_reported_only_as_a_p_value_is_not_given_structure() -> None:
    def record(outer: dict) -> Graph:
        ref = lambda i: {"@id": i}  # noqa: E731
        return Graph().parse(data=json.dumps({
            "@context": {"@vocab": NS}, "@type": "Investigation",
            "hasArm": [{"@type": "Arm", "hasObservation": [{"@id": f"_:{arm}{who}", "@type": "Observation"} for who in "xy"]}
                       for arm in "ab"],
            "hasFinding": [
                {"@id": "_:in_x", "@type": "Finding", "compares": [ref("_:ax"), ref("_:bx")]},
                {"@id": "_:in_y", "@type": "Finding", "compares": [ref("_:ay"), ref("_:by")]},
                {"@type": "Finding", "name": "Interaction", "compares": [ref("_:in_x"), ref("_:in_y")], **outer},
            ]}), format="json-ld")

    with pytest.raises(AssertionError):
        no_scaffolding_without_a_number(record({"hasHypothesisTest": {"@type": "HypothesisTest", "pValue": 0.84}}))
    no_scaffolding_without_a_number(record({"hasHypothesisTest": {"@type": "FTest", "testStatistic": 5.5, "pValue": 0.02}}))
    no_scaffolding_without_a_number(record({"hasEffectEstimate": {"@type": "EffectEstimate", "pointEstimate": 3.15}}))


def test_typed_findings_follow_the_shape_for_their_type(example: Graph) -> None:
    for finding, kind in example.subject_objects(EV("comparisonType")):
        SHAPES[str(kind)[len(NS):]](example, finding, _parts(example, finding))


def test_a_difference_in_differences_over_observations_is_rejected() -> None:
    g = Graph()
    g.parse(data=json.dumps({
        "@context": {"@vocab": NS},
        "@type": "Investigation",
        "hasArm": [
            {"@type": "Arm", "hasObservation": [{"@id": "_:a1", "@type": "Observation"}, {"@id": "_:a2", "@type": "Observation"}]},
            {"@type": "Arm", "hasObservation": [{"@id": "_:b1", "@type": "Observation"}, {"@id": "_:b2", "@type": "Observation"}]},
        ],
        "hasFinding": {"@id": "_:f", "@type": "Finding", "comparator": {"@id": "_:b1"},
                       "compares": [{"@id": "_:a1"}, {"@id": "_:a2"}, {"@id": "_:b1"}, {"@id": "_:b2"}]},
    }), format="json-ld")
    finding = next(g.subjects(RDF.type, EV("Finding")))
    with pytest.raises(AssertionError):
        _difference_in_differences(g, finding, _parts(g, finding))
