"""The SHACL shapes accept every example and reject the mistakes they exist to catch.

The shapes also drive the record builder in form/, so a shape that is wrong
here produces a wrong form there."""

import copy
import json

import pytest
from pyshacl import validate
from rdflib import Graph

from conftest import NS, ROOT, example_sources

EXAMPLES = example_sources()


@pytest.fixture(scope="session")
def shapes() -> Graph:
    return Graph().parse(ROOT / "shapes" / "evrepo-core-shapes.ttl")


def problems(record: Graph, shapes: Graph, ontology: Graph) -> str:
    """Validation messages for a record, empty if it conforms.

    The ontology is validated alongside the record so that sh:class can see
    the concept schemes and that an Outcome is a Variable."""
    conforms, _, text = validate(record + ontology, shacl_graph=shapes, advanced=True)
    return "" if conforms else text


def test_counts_of_different_units_are_not_compared(shapes: Graph, ontology: Graph) -> None:
    """Seven knowledge areas are not more than five people."""

    def edit(inv: dict) -> None:
        inv["hasArm"][0].update(n=10, unitOfAnalysis="pupil")
        inv["hasArm"][0]["hasObservation"]["unitOfAnalysis"] = "test item"

    assert problems(broken(edit), shapes, ontology) == ""


def test_a_study_a_group_or_a_measurement_may_be_in_several_settings(shapes: Graph, ontology: Graph) -> None:
    """A multi-centre trial took place in each of its centres."""
    sites = [{"@id": "_:leeds", "@type": "Setting", "name": "Leeds"}, {"@id": "_:perth", "@type": "Setting", "name": "Perth"}]

    def edit(inv: dict) -> None:
        inv["hasSetting"] = sites
        inv["hasArm"][0]["hasSetting"] = [{"@id": "_:leeds"}, {"@id": "_:perth"}]
        inv["hasArm"][0]["hasObservation"]["hasSetting"] = [{"@id": "_:leeds"}, {"@id": "_:perth"}]

    assert problems(broken(edit), shapes, ontology) == ""


def test_two_times_may_follow_the_same_one(shapes: Graph, ontology: Graph) -> None:
    """Both come after baseline, and the paper does not say which of the two is first."""

    def edit(inv: dict) -> None:
        baseline, week12, relapse = _times(inv, "baseline", "week 12", "at first relapse")
        week12["follows"] = {"@id": "_:t_baseline"}
        relapse["follows"] = {"@id": "_:t_baseline"}

    assert problems(broken(edit), shapes, ontology) == ""


def test_who_is_measured_need_not_be_who_was_allocated(shapes: Graph, ontology: Graph) -> None:
    """Teachers were trained and pupils were tested: neither is part of the other."""

    def edit(inv: dict) -> None:
        inv["hasArm"][0]["hasPopulation"] = {"@type": "Population", "name": "Teachers given the training"}
        inv["hasArm"][0]["hasObservation"]["hasPopulation"] = {"@type": "Population", "name": "Pupils of those teachers"}

    assert problems(broken(edit), shapes, ontology) == ""


def test_an_observation_may_state_a_population_when_its_arm_states_none(shapes: Graph, ontology: Graph) -> None:
    """A subgroup of the study, in an Arm nobody described."""

    def edit(inv: dict) -> None:
        inv["hasPopulation"] = {"@id": "_:all", "@type": "Population", "name": "Kindergarten pupils"}
        inv["hasArm"][1]["hasPopulation"] = {"@id": "_:all"}
        inv["hasArm"][0]["hasObservation"]["hasPopulation"] = {
            "@type": "Population", "name": "Girls", "subPopulationOf": {"@id": "_:all"}}

    assert problems(broken(edit), shapes, ontology) == ""


def test_time_points_may_be_put_in_order(shapes: Graph, ontology: Graph) -> None:
    """A chain: each time follows the one before. One with no known place is left out of it."""

    def edit(inv: dict) -> None:
        week0, week8, week12, relapse = _times(inv, "week 0", "week 8", "week 12", "at first relapse")
        week8["follows"] = {"@id": "_:t_week 0"}
        week12["follows"] = {"@id": "_:t_week 8"}

    assert problems(broken(edit), shapes, ontology) == ""


@pytest.mark.parametrize("source", EXAMPLES, ids=lambda source: source[0])
def test_example_conforms(source, shapes: Graph, ontology: Graph) -> None:
    record = Graph().parse(data=source[1], format="json-ld")
    assert problems(record, shapes, ontology) == ""


def two_arm_trial() -> dict:
    return json.loads((ROOT / "examples" / "two-arm-trial.jsonld").read_text())


def broken(edit) -> Graph:
    doc = copy.deepcopy(two_arm_trial())
    edit(doc["hasInvestigation"])
    return Graph().parse(data=json.dumps(doc), format="json-ld")


def _one_observation(inv: dict) -> None:
    inv["hasFinding"]["compares"] = [{"@id": "_:music_post"}]


def _same_arm_for_between_groups(inv: dict) -> None:
    extra = {"@id": "_:music_other", "@type": "Observation", "measures": {"@id": "_:isf"}}
    inv["hasArm"][0]["hasObservation"] = [inv["hasArm"][0]["hasObservation"], extra]
    inv["hasFinding"]["compares"] = [{"@id": "_:music_post"}, {"@id": "_:music_other"}]
    inv["hasFinding"]["comparator"] = {"@id": "_:music_other"}


def _between_groups_at_different_times(inv: dict) -> None:
    inv["hasArm"][1]["hasObservation"]["hasTimePoint"] = {"@type": "TimePoint", "name": "six-week follow-up"}


def _same_population_for_between_groups(inv: dict) -> None:
    _same_arm_for_between_groups(inv)
    for observation in inv["hasArm"][0]["hasObservation"]:
        observation["hasPopulation"] = {"@id": "_:everyone", "@type": "Population", "name": "Everyone in the group"}


def _change_over_time_without_comparator(inv: dict) -> None:
    inv["hasFinding"]["comparisonType"] = {"@id": NS + "changeOverTime"}


def _change_over_time_at_one_time_point(inv: dict) -> None:
    """Two Observations of one Arm that point at the same TimePoint are not a change over time."""
    first = inv["hasArm"][0]["hasObservation"]
    second = {"@id": "_:music_again", "@type": "Observation", "measures": {"@id": "_:isf"}, "hasTimePoint": {"@id": "_:post"}}
    inv["hasArm"][0]["hasObservation"] = [first, second]
    inv["hasFinding"].update(comparisonType={"@id": NS + "changeOverTime"},
                             compares=[{"@id": "_:music_post"}, {"@id": "_:music_again"}], comparator={"@id": "_:music_again"})


def _comparator_not_compared(inv: dict) -> None:
    extra = {"@id": "_:control_other", "@type": "Observation", "measures": {"@id": "_:isf"}}
    inv["hasArm"][1]["hasObservation"] = [inv["hasArm"][1]["hasObservation"], extra]
    inv["hasFinding"]["comparator"] = {"@id": "_:control_other"}


def _comparator_among_three(inv: dict) -> None:
    extra = {"@id": "_:third", "@type": "Observation", "measures": {"@id": "_:isf"}}
    inv["hasArm"].append({"@type": "Arm", "name": "A third group", "hasObservation": extra})
    inv["hasFinding"]["compares"] = list(inv["hasFinding"]["compares"]) + [{"@id": "_:third"}]


def _difference_in_differences_over_observations(inv: dict) -> None:
    inv["hasFinding"]["comparisonType"] = {"@id": NS + "differenceInDifferences"}


def _second_degrees_of_freedom_on_a_t_test(inv: dict) -> None:
    inv["hasFinding"]["hasEffectEstimate"]["hasHypothesisTest"] = {
        "@type": "PairedTTest", "testStatistic": 2.1, "degreesOfFreedom": 40, "denominatorDegreesOfFreedom": 3}


def _degrees_of_freedom_on_a_z_test(inv: dict) -> None:
    inv["hasFinding"]["hasEffectEstimate"]["hasHypothesisTest"] = {
        "@type": "ZTest", "testStatistic": 2.1, "degreesOfFreedom": 40}


def _p_value_above_one(inv: dict) -> None:
    inv["hasFinding"]["hasEffectEstimate"]["hasHypothesisTest"] = {"@type": "Anova", "pValue": 1.2}


def _benchmark_that_is_not_the_comparator(inv: dict) -> None:
    benchmark = {"@id": "_:target", "@type": "Benchmark", "name": "Target score", "comparatorValue": 12}
    inv["hasFinding"]["compares"] = [{"@id": "_:music_post"}, benchmark]
    inv["hasFinding"]["comparator"] = {"@id": "_:music_post"}


def _benchmark_with_no_name(inv: dict) -> None:
    inv["hasFinding"]["compares"] = [{"@id": "_:music_post"}, {"@id": "_:target"}]
    inv["hasFinding"]["comparator"] = {"@id": "_:target", "@type": "Benchmark", "comparatorValue": 12}


def _concerns_something_unmeasured(inv: dict) -> None:
    inv["hasFinding"]["concerns"] = {"@type": "Outcome", "name": "Something else"}


def _observation_larger_than_arm(inv: dict) -> None:
    inv["hasArm"][0]["n"] = 10


def _population_part_of_itself(inv: dict) -> None:
    inv["hasPopulation"] = {"@id": "_:all", "@type": "Population", "name": "Pupils", "subPopulationOf": {"@id": "_:all"}}


def _arm_population_not_part_of_the_study(inv: dict) -> None:
    inv["hasPopulation"] = {"@type": "Population", "name": "Kindergarten pupils"}
    inv["hasArm"][0]["hasPopulation"] = {"@type": "Population", "name": "Pupils given music therapy"}


def _observation_on_another_arms_population(inv: dict) -> None:
    inv["hasArm"][0]["hasPopulation"] = {"@type": "Population", "name": "Pupils given music therapy"}
    inv["hasArm"][1]["hasPopulation"] = {"@id": "_:others", "@type": "Population", "name": "Pupils taught as usual"}
    inv["hasArm"][0]["hasObservation"]["hasPopulation"] = {
        "@type": "Population", "name": "Girls taught as usual", "subPopulationOf": {"@id": "_:others"}}


def _observation_on_another_arms_population_when_its_own_states_none(inv: dict) -> None:
    inv["hasArm"][1]["hasPopulation"] = {"@id": "_:others", "@type": "Population", "name": "Pupils taught as usual"}
    inv["hasArm"][0]["hasObservation"]["hasPopulation"] = {"@id": "_:others"}


def _outcome_that_is_also_a_characteristic(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["measures"]["@type"] = ["Outcome", "Characteristic"]


def _study_observation_larger_than_the_study(inv: dict) -> None:
    inv["n"] = 42
    inv["hasObservation"] = {"@type": "ContinuousObservation", "measures": {"@id": "_:isf"}, "n": 60, "mean": 13.1}


def _negative_sd(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["sd"] = -1


def _text_for_a_number(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["mean"] = "about fourteen"


def _times(inv: dict, *names: str) -> list:
    """Hang extra TimePoints off the study by giving the first Arm an Observation at each."""
    nodes = [{"@id": f"_:t_{name}", "@type": "TimePoint", "name": name} for name in names]
    first = inv["hasArm"][0]["hasObservation"]
    inv["hasArm"][0]["hasObservation"] = [first] + [
        {"@type": "Observation", "measures": {"@id": "_:isf"}, "hasTimePoint": node} for node in nodes]
    return nodes


def _time_point_that_follows_two(inv: dict) -> None:
    week0, week8, week12 = _times(inv, "week 0", "week 8", "week 12")
    week8["follows"] = {"@id": "_:t_week 0"}
    week12["follows"] = [{"@id": "_:t_week 8"}, {"@id": "_:t_week 0"}]


def _time_point_that_follows_itself(inv: dict) -> None:
    (week0,) = _times(inv, "week 0")
    week0["follows"] = {"@id": "_:t_week 0"}


def _time_points_in_a_ring(inv: dict) -> None:
    week0, week8, week12 = _times(inv, "week 0", "week 8", "week 12")
    week0["follows"] = {"@id": "_:t_week 12"}
    week8["follows"] = {"@id": "_:t_week 0"}
    week12["follows"] = {"@id": "_:t_week 8"}


def _time_point_that_follows_something_else(inv: dict) -> None:
    (week0,) = _times(inv, "week 0")
    week0["follows"] = {"@id": "_:isf"}


def _as_dichotomous(inv: dict, **numbers) -> None:
    observation = inv["hasArm"][0]["hasObservation"]
    for prop in ("mean", "sd", "se"):
        observation.pop(prop, None)
    observation.update({"@type": "DichotomousObservation"}, **numbers)


def _percentage_above_one_hundred(inv: dict) -> None:
    _as_dichotomous(inv, n=20, percentage=250)


def _percentage_that_is_not_the_share_of_its_group(inv: dict) -> None:
    _as_dichotomous(inv, n=20, events=5, percentage=40)


def _more_events_than_units(inv: dict) -> None:
    _as_dichotomous(inv, n=20, events=30)


def _mean_of_a_dichotomous_observation(inv: dict) -> None:
    _as_dichotomous(inv, n=20, events=5, mean=0.25)


def _events_of_a_continuous_observation(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["events"] = 5


def _quartiles_out_of_order(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"].update(median=14, lowerQuartile=18, upperQuartile=11)


def _two_units_for_one_variable(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["measures"]["measurementUnit"] = ["sounds per minute", "sounds"]


def _direction_that_is_not_a_direction(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["measures"]["desirableDirection"] = {"@id": NS + "betweenGroups"}


def _two_directions_for_one_variable(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["measures"]["desirableDirection"] = [
        {"@id": NS + "higherIsBetter"}, {"@id": NS + "lowerIsBetter"}]


def _shared_concept_written_as_text(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["measures"]["sharedConcept"] = "Early literacy"


def _intervention_shared_concept_written_as_text(inv: dict) -> None:
    inv["hasArm"][0]["hasIntervention"]["sharedConcept"] = "Phonics teaching"


def _exposure_shared_concept_written_as_text(inv: dict) -> None:
    inv["hasArm"][0]["hasExposure"] = {"@type": "Exposure", "name": "Flooded home", "sharedConcept": "Flooding"}


def _unknown_metric(inv: dict) -> None:
    inv["hasFinding"]["hasEffectEstimate"]["effectSizeMetric"] = {"@id": NS + "betweenGroups"}


def _study_observation_on_one_arms_population(inv: dict) -> None:
    inv["hasArm"][0]["hasPopulation"] = {"@id": "_:music_pupils", "@type": "Population", "name": "Pupils given music therapy"}
    inv["hasObservation"] = {
        "@type": "Observation", "measures": {"@id": "_:isf"},
        "hasPopulation": {"@type": "Population", "name": "Girls given music therapy", "subPopulationOf": {"@id": "_:music_pupils"}}}


def _observation_in_two_arms(inv: dict) -> None:
    inv["hasArm"][1]["hasObservation"] = [inv["hasArm"][1]["hasObservation"], {"@id": "_:music_post"}]


def _observation_in_an_arm_and_the_study(inv: dict) -> None:
    inv["hasObservation"] = {"@id": "_:music_post"}


def _observation_confidence_level_as_a_percentage(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["confidenceLevel"] = 95


def _observation_confidence_level_of_one(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["confidenceLevel"] = 1


def _no_arms(inv: dict) -> None:
    del inv["hasArm"], inv["hasFinding"]


def _bare_study_factor(inv: dict) -> None:
    inv["hasArm"][0]["hasIntervention"]["@type"] = "StudyFactor"


def _intervention_that_is_also_an_exposure(inv: dict) -> None:
    inv["hasArm"][0]["hasIntervention"]["@type"] = ["Intervention", "Exposure"]


def _exposure_with_no_name(inv: dict) -> None:
    inv["hasArm"][1]["hasExposure"] = {"@type": "Exposure"}


MISTAKES = {
    _one_observation: "compares at least two things",
    _same_arm_for_between_groups: "from at least two groups",
    _same_population_for_between_groups: "from at least two groups",
    _between_groups_at_different_times: "compares groups at the same time",
    _change_over_time_without_comparator: "change-over-time Finding",
    _change_over_time_at_one_time_point: "change-over-time Finding",
    _comparator_not_compared: "comparator must be one of the things",
    _comparator_among_three: "names a comparator compares exactly two things",
    _difference_in_differences_over_observations: "compares two change-over-time Findings",
    _second_degrees_of_freedom_on_a_t_test: "Only an F-test has denominator degrees of freedom",
    _degrees_of_freedom_on_a_z_test: "A z-test has no degrees of freedom",
    _p_value_above_one: "MaxInclusiveConstraintComponent",
    _benchmark_that_is_not_the_comparator: "A Benchmark is the comparator",
    _benchmark_with_no_name: "MinCountConstraintComponent",
    _concerns_something_unmeasured: "may only concern a Variable",
    _observation_larger_than_arm: "cannot count more units than",
    _population_part_of_itself: "cannot be part of itself",
    _arm_population_not_part_of_the_study: "the study's Population or part of it",
    _observation_on_another_arms_population: "belongs to a different Arm",
    _observation_on_another_arms_population_when_its_own_states_none: "belongs to a different Arm",
    _outcome_that_is_also_a_characteristic: "an Outcome or a Characteristic, not both",
    _study_observation_larger_than_the_study: "cannot count more units than",
    _negative_sd: "MinInclusiveConstraintComponent",
    _text_for_a_number: "OrConstraintComponent",
    _time_point_that_follows_two: "follows at most one other",
    _time_point_that_follows_itself: "cannot come after itself",
    _time_points_in_a_ring: "cannot come after itself",
    _time_point_that_follows_something_else: "follows another TimePoint",
    _percentage_above_one_hundred: "A percentage is between 0 and 100",
    _percentage_that_is_not_the_share_of_its_group: "the share of this Observation's own units",
    _more_events_than_units: "LessThanOrEqualsConstraintComponent",
    _mean_of_a_dichotomous_observation: "is counted, not averaged",
    _events_of_a_continuous_observation: "is summarised, not counted",
    _quartiles_out_of_order: "lower quartile cannot be above the upper",
    _unknown_metric: "ClassConstraintComponent",
    _shared_concept_written_as_text: "points at a concept in a vocabulary",
    _intervention_shared_concept_written_as_text: "points at a concept in a vocabulary",
    _exposure_shared_concept_written_as_text: "points at a concept in a vocabulary",
    _direction_that_is_not_a_direction: "ClassConstraintComponent",
    _two_directions_for_one_variable: "MaxCountConstraintComponent",
    _two_units_for_one_variable: "MaxCountConstraintComponent",
    _no_arms: "MinCountConstraintComponent",
    _observation_confidence_level_as_a_percentage: "MaxExclusiveConstraintComponent",
    _observation_confidence_level_of_one: "MaxExclusiveConstraintComponent",
    _study_observation_on_one_arms_population: "rests on one Arm's Population",
    _observation_in_two_arms: "belongs to one Arm, or to the study",
    _observation_in_an_arm_and_the_study: "belongs to one Arm, or to the study",
    _bare_study_factor: "never a bare StudyFactor",
    _intervention_that_is_also_an_exposure: "exactly one of them",
    _exposure_with_no_name: "MinCountConstraintComponent",
}


def test_a_study_observation_may_rest_on_a_population_several_arms_share(shapes: Graph, ontology: Graph) -> None:
    """The same people in both Arms, as in a crossover: a result on some of
    them is not one Arm's."""

    def edit(inv: dict) -> None:
        inv["hasArm"][0]["hasPopulation"] = {"@id": "_:pupils", "@type": "Population", "name": "Pupils"}
        inv["hasArm"][1]["hasPopulation"] = {"@id": "_:pupils"}
        inv["hasObservation"] = {
            "@type": "Observation", "measures": {"@id": "_:isf"},
            "hasPopulation": {"@type": "Population", "name": "Girls", "subPopulationOf": {"@id": "_:pupils"}}}

    assert problems(broken(edit), shapes, ontology) == ""


def test_an_arm_may_be_set_apart_by_an_exposure(shapes: Graph, ontology: Graph) -> None:
    """A cohort study compares people who were flooded with people who were
    not. Nobody applied the flood, so it is an Exposure, not an Intervention."""

    def edit(inv: dict) -> None:
        del inv["hasArm"][0]["hasIntervention"]
        inv["hasArm"][0]["hasExposure"] = {"@type": "Exposure", "name": "Home flooded"}

    assert problems(broken(edit), shapes, ontology) == ""


def test_an_arm_may_have_an_intervention_and_an_exposure(shapes: Graph, ontology: Graph) -> None:
    """A programme delivered only to flooded households: both set the Arm apart."""

    def edit(inv: dict) -> None:
        inv["hasArm"][0]["hasExposure"] = {"@type": "Exposure", "name": "Home flooded"}

    assert problems(broken(edit), shapes, ontology) == ""


def test_an_arm_may_have_nothing_measured_on_it(shapes: Graph, ontology: Graph) -> None:
    """A group the design created is part of the study whether or not the
    paper reports a figure for it."""

    def edit(inv: dict) -> None:
        inv["hasArm"].append({"@type": "Arm", "name": "Waiting list"})

    assert problems(broken(edit), shapes, ontology) == ""


def test_a_rule_about_observations_names_every_kind(shapes: Graph) -> None:
    """The form's SHACL engine does not follow subclasses, so a shape that
    targets Observation must name the kinds of Observation too."""
    from rdflib import URIRef
    from rdflib.namespace import SH
    kinds = {URIRef(NS + name) for name in ("Observation", "DichotomousObservation", "ContinuousObservation")}
    for shape in set(shapes.subjects(SH.targetClass, URIRef(NS + "Observation"))):
        assert kinds <= set(shapes.objects(shape, SH.targetClass)), shape


def test_groups_compared_with_no_time_stated_are_accepted(shapes: Graph, ontology: Graph) -> None:
    """The rule is that stated times agree, not that every Observation states one."""

    def edit(inv: dict) -> None:
        del inv["hasArm"][1]["hasObservation"]["hasTimePoint"]

    assert problems(broken(edit), shapes, ontology) == ""


def did_trial(edit) -> Graph:
    doc = json.loads((ROOT / "examples" / "did-cluster-trial.jsonld").read_text())
    nodes = {}

    def index(node) -> None:
        if isinstance(node, dict):
            if "@id" in node and len(node) > 1:
                nodes[node["@id"]] = node
            for value in node.values():
                index(value)
        elif isinstance(node, list):
            for value in node:
                index(value)

    index(doc)
    edit(nodes)
    return Graph().parse(data=json.dumps(doc), format="json-ld")


def test_a_difference_in_differences_is_over_the_same_two_times(shapes: Graph, ontology: Graph) -> None:
    """Each change is valid alone, but one group's runs to a later time than the other's."""

    def edit(nodes: dict) -> None:
        nodes["_:control_endline"]["hasTimePoint"] = {"@type": "TimePoint", "name": "one year after endline"}

    assert "over the same two times" in problems(did_trial(edit), shapes, ontology)


def test_a_difference_in_differences_runs_both_changes_from_the_same_time(shapes: Graph, ontology: Graph) -> None:
    """One change is endline minus baseline and the other baseline minus endline."""

    def edit(nodes: dict) -> None:
        nodes["_:control_change"]["comparator"] = {"@id": "_:control_endline"}

    assert "start from the same time" in problems(did_trial(edit), shapes, ontology)


def test_a_difference_in_differences_reported_only_as_a_p_value_is_still_nested(shapes: Graph, ontology: Graph) -> None:
    """No estimate, and no figures for either change: the nesting is what says what was compared."""
    doc = json.loads((ROOT / "examples" / "did-cluster-trial.jsonld").read_text())
    (outer,) = [f for f in doc["hasInvestigation"]["hasFinding"] if "differenceInDifferences" in json.dumps(f.get("comparisonType"))]
    del outer["hasEffectEstimate"]
    outer["hasHypothesisTest"] = {"@type": "HypothesisTest", "pValue": 0.08}
    assert problems(Graph().parse(data=json.dumps(doc), format="json-ld"), shapes, ontology) == ""


@pytest.mark.parametrize("edit", MISTAKES, ids=lambda f: f.__name__.strip("_"))
def test_mistake_is_rejected(edit, shapes: Graph, ontology: Graph) -> None:
    assert MISTAKES[edit] in problems(broken(edit), shapes, ontology)


def test_every_shape_path_is_a_core_term(shapes: Graph, ontology: Graph) -> None:
    """A form field for a property the ontology does not define would produce
    records the ontology tests reject."""
    from rdflib import URIRef
    from rdflib.namespace import SH

    from test_ontology import core_terms

    paths = {str(o) for o in shapes.objects(None, SH.path) if isinstance(o, URIRef)}
    assert {p for p in paths if p.startswith(NS)} - core_terms(ontology) == set()


def node_classes(ontology: Graph) -> set:
    """The kinds of node a form fills in.

    Concepts, and classes the ontology defines by listing their members
    (owl:oneOf), such as CodingStatus and PValueComparator, are values picked
    in a form, not nodes filled in. LinkedDataEnhancement only wraps a
    reference. StudyFactor is abstract: a form fills in an Intervention or an
    Exposure, never a bare StudyFactor. These are all left out.
    """
    from rdflib import OWL, RDF, RDFS, SKOS, URIRef

    classes = {c for c in ontology.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef) and str(c).startswith(NS)}
    concepts = {c for c in classes if SKOS.Concept in ontology.transitive_objects(c, RDFS.subClassOf)}
    defined_by_members = {c for c in classes if (c, OWL.oneOf, None) in ontology}
    return classes - concepts - defined_by_members - {URIRef(NS + "LinkedDataEnhancement"), URIRef(NS + "StudyFactor")}


def offered(shapes: Graph, cls) -> set:
    """The properties a form offers on a node of this class."""
    from rdflib.namespace import SH

    return {path
            for shape in shapes.subjects(SH.targetClass, cls)
            for prop in shapes.objects(shape, SH.property)
            for path in shapes.objects(prop, SH.path)}


def test_every_kind_of_node_offers_supporting_text_and_where_it_is(shapes: Graph, ontology: Graph) -> None:
    """A form has a place for the passage from the source, and where it is, on
    every kind of node."""
    from rdflib import URIRef

    provenance = {URIRef(NS + "supportingText"), URIRef(NS + "sourceLocation")}
    nodes = node_classes(ontology)
    assert {str(c)[len(NS):] for c in nodes if not provenance <= offered(shapes, c)} == set()


def test_every_kind_of_node_offers_a_name_and_a_description(shapes: Graph, ontology: Graph) -> None:
    """A form has a place for a name and a description on every kind of node.

    Hypothesis tests, effect estimates and coding annotations, and their
    kinds, are left out: their forms do not offer both.
    """
    from rdflib import RDFS, URIRef

    naming = {URIRef(NS + "name"), URIRef(NS + "description")}
    left_out = {URIRef(NS + c) for c in ("HypothesisTest", "EffectEstimate", "CodingAnnotation")}
    nodes = {c for c in node_classes(ontology)
             if not left_out & set(ontology.transitive_objects(c, RDFS.subClassOf))}
    assert {str(c)[len(NS):] for c in nodes if not naming <= offered(shapes, c)} == set()
