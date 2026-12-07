"""Every example must be expressible with the ontology as it stands."""

import json

import pytest
from rdflib import RDF, RDFS, Graph, URIRef

from conftest import NS, example_sources, with_inferred_types
from test_ontology import core_terms, domain_classes

def with_superclasses(ontology: Graph, classes: set) -> set:
    """An Outcome is a Variable; a typed coding annotation is a CodingAnnotation."""
    return {parent for cls in classes for parent in ontology.transitive_objects(cls, RDFS.subClassOf)}


EXAMPLES = example_sources()


@pytest.fixture(params=EXAMPLES, ids=lambda source: source[0])
def example(request: pytest.FixtureRequest, ontology: Graph) -> Graph:
    return with_inferred_types(Graph().parse(data=request.param[1], format="json-ld"), ontology)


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


def test_an_observation_is_of_one_kind(example: Graph) -> None:
    """Experiment. A measure is counted or it is averaged, not both."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    both = set(example.subjects(RDF.type, ev("DichotomousObservation"))) & set(
        example.subjects(RDF.type, ev("ContinuousObservation")))
    assert both == set()


def test_a_percentage_agrees_with_its_count(example: Graph) -> None:
    """Experiment. A percentage is the share of the Observation's own units
    that had the outcome. Where the count and n are also recorded, the three
    agree to within one percentage point; if they do not, the percentage is
    of some other group and n says the wrong thing."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    for obs, percentage in example.subject_objects(ev("percentage")):
        events, n = example.value(obs, ev("events")), example.value(obs, ev("n"))
        if events is not None and n is not None and float(n) > 0:
            assert abs(100 * float(events) / float(n) - float(percentage)) <= 1, (events, n, percentage)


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


def test_an_observation_belongs_to_one_arm_or_to_the_study(example: Graph) -> None:
    """An Observation is one group's figures. Listed under two Arms, or under
    an Arm and the study, it would say two things about whose they are."""
    has_obs = URIRef(NS + "hasObservation")
    for observation in set(example.objects(None, has_obs)):
        assert len(set(example.subjects(has_obs, observation))) == 1, observation


def test_a_study_observation_does_not_rest_on_one_arms_population(example: Graph) -> None:
    """Observations on the Investigation are for results across its Arms. One
    whose Population lies inside a single Arm's is a measurement on that Arm."""
    ev = lambda name: URIRef(NS + name)  # noqa: E731
    for study in set(example.subjects(ev("hasArm"), None)):
        whole = set(example.objects(study, ev("hasPopulation")))
        for observation in example.objects(study, ev("hasObservation")):
            for measured in example.objects(observation, ev("hasPopulation")):
                inside = set(example.transitive_objects(measured, ev("subPopulationOf")))
                arms = {arm for arm in example.objects(study, ev("hasArm"))
                        if inside & (set(example.objects(arm, ev("hasPopulation"))) - whole)}
                assert len(arms) != 1, observation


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
