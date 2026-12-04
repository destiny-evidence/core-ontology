"""The SHACL shapes accept every example and reject the mistakes they exist to catch.

The shapes also drive the record builder in form/, so a shape that is wrong
here produces a wrong form there."""

import copy
import json

import pytest
from pyshacl import validate
from rdflib import Graph

from conftest import NS, ROOT, example_sources, shape_figures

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
    inv["hasObservation"] = {"@type": "Observation", "measures": {"@id": "_:isf"}, "n": 60, "mean": 13.1}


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


def _estimate(inv: dict) -> dict:
    return inv["hasFinding"]["hasEffectEstimate"]


def _observations(inv: dict) -> list:
    return [arm["hasObservation"] for arm in inv["hasArm"]]


def _estimate_that_is_not_an_estimate(inv: dict) -> None:
    _estimate(inv)["@type"] = "PairedTTest"


def _ratio_of_zero(inv: dict) -> None:
    _estimate(inv).update({"@type": "OddsRatio", "pointEstimate": 0, "confidenceIntervalLower": 0.5, "confidenceIntervalUpper": 1.5})


def _ratio_interval_below_zero(inv: dict) -> None:
    _estimate(inv).update({"@type": "RiskRatio", "pointEstimate": 1.2})


def _correlation_above_one(inv: dict) -> None:
    del inv["hasFinding"]["comparator"], inv["hasFinding"]["comparisonType"]
    _estimate(inv).update({"@type": "Correlation", "pointEstimate": 1.2, "confidenceIntervalLower": 0.5, "confidenceIntervalUpper": 0.9})


def _correlation_with_a_comparator(inv: dict) -> None:
    _estimate(inv).update({"@type": "Correlation", "pointEstimate": 0.3, "confidenceIntervalLower": 0.1, "confidenceIntervalUpper": 0.5})


def _difference_with_no_comparator(inv: dict) -> None:
    del inv["hasFinding"]["comparator"]


def _computed_from_nothing(inv: dict) -> None:
    del _estimate(inv)["derivedFrom"]
    _estimate(inv)["estimateSource"] = {"@id": NS + "computedFromStats"}


def _standardised_difference_computed_without_spread(inv: dict) -> None:
    _estimate(inv).update({"@type": "HedgesG", "pointEstimate": 0.31, "estimateSource": {"@id": NS + "computedFromStats"}})
    del _estimate(inv)["standardError"], _estimate(inv)["confidenceIntervalLower"], _estimate(inv)["confidenceIntervalUpper"]
    for observation in _observations(inv):
        del observation["sd"]


def _ratio_computed_without_events(inv: dict) -> None:
    _estimate(inv).update({"@type": "OddsRatio", "pointEstimate": 1.4, "estimateSource": {"@id": NS + "computedFromStats"}})
    del _estimate(inv)["standardError"], _estimate(inv)["confidenceIntervalLower"], _estimate(inv)["confidenceIntervalUpper"]


def _study_observation_on_one_arms_population(inv: dict) -> None:
    inv["hasArm"][0]["hasPopulation"] = {"@id": "_:music_pupils", "@type": "Population", "name": "Pupils given music therapy"}
    inv["hasObservation"] = {
        "@type": "Observation", "measures": {"@id": "_:isf"},
        "hasPopulation": {"@type": "Population", "name": "Girls given music therapy", "subPopulationOf": {"@id": "_:music_pupils"}}}


def _observation_in_two_arms(inv: dict) -> None:
    inv["hasArm"][1]["hasObservation"] = [inv["hasArm"][1]["hasObservation"], {"@id": "_:music_post"}]


def _observation_in_an_arm_and_the_study(inv: dict) -> None:
    inv["hasObservation"] = {"@id": "_:music_post"}


def _no_arms(inv: dict) -> None:
    del inv["hasArm"], inv["hasFinding"]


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
    _estimate_that_is_not_an_estimate: "ClassConstraintComponent",
    _ratio_of_zero: "A ratio is greater than zero",
    _ratio_interval_below_zero: "A ratio's interval does not go below zero",
    _correlation_above_one: "lies between -1 and 1",
    _correlation_with_a_comparator: "names no comparator",
    _difference_with_no_comparator: "names its comparator",
    _computed_from_nothing: "each have a mean",
    _standardised_difference_computed_without_spread: "each have a mean and an SD or SE",
    _ratio_computed_without_events: "each have events and n",
    _no_arms: "MinCountConstraintComponent",
    _study_observation_on_one_arms_population: "rests on one Arm's Population",
    _observation_in_two_arms: "belongs to one Arm, or to the study",
    _observation_in_an_arm_and_the_study: "belongs to one Arm, or to the study",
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


def test_an_arm_may_have_nothing_measured_on_it(shapes: Graph, ontology: Graph) -> None:
    """A group the design created is part of the study whether or not the
    paper reports a figure for it."""

    def edit(inv: dict) -> None:
        inv["hasArm"].append({"@type": "Arm", "name": "Waiting list"})

    assert problems(broken(edit), shapes, ontology) == ""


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


def test_a_metric_with_no_class_is_named(shapes: Graph, ontology: Graph) -> None:
    def edit(inv: dict) -> None:
        _estimate(inv).update({"@type": "EffectEstimate", "name": "Normalized gain"})

    assert problems(broken(edit), shapes, ontology) == ""


def test_a_contrast_with_no_comparison_type_may_report_a_difference(shapes: Graph, ontology: Graph) -> None:
    """Nothing can yet say which side of a contrast between groups of Arms is
    which, so a difference on an untyped Finding is not asked for a comparator."""

    def edit(inv: dict) -> None:
        del inv["hasFinding"]["comparator"], inv["hasFinding"]["comparisonType"]

    assert problems(broken(edit), shapes, ontology) == ""


def test_an_association_may_report_a_ratio_with_no_comparator(shapes: Graph, ontology: Graph) -> None:
    """An odds ratio from a regression takes its direction from the regression,
    not from a comparator."""
    doc = json.loads(shape_figures.snippets()["5-association"])
    doc["hasFinding"]["hasEffectEstimate"] = {
        "@type": "OddsRatio", "pointEstimate": 1.4, "confidenceIntervalLower": 1.1, "confidenceIntervalUpper": 1.8}
    assert problems(Graph().parse(data=json.dumps(doc), format="json-ld"), shapes, ontology) == ""


def test_a_ratio_interval_may_be_rounded_to_zero(shapes: Graph, ontology: Graph) -> None:
    """OR 0.02 (0.00 to 0.31), as the paper prints it."""

    def edit(inv: dict) -> None:
        _estimate(inv).update({"@type": "OddsRatio", "pointEstimate": 0.02,
                               "confidenceIntervalLower": 0, "confidenceIntervalUpper": 0.31})
        del _estimate(inv)["standardError"]

    assert problems(broken(edit), shapes, ontology) == ""


def test_a_risk_difference_may_be_in_percentage_points(shapes: Graph, ontology: Graph) -> None:
    """12.5 percentage points, recorded as the paper gives it."""

    def edit(inv: dict) -> None:
        _estimate(inv).update({"@type": "RiskDifference", "pointEstimate": 12.5,
                               "confidenceIntervalLower": 4.0, "confidenceIntervalUpper": 21.0})

    assert problems(broken(edit), shapes, ontology) == ""


def test_estimates_computed_from_the_figures_they_need_are_accepted(shapes: Graph, ontology: Graph) -> None:
    """A standardised difference from means and SEs; a ratio from events and n."""

    def from_se(inv: dict) -> None:
        _estimate(inv).update({"@type": "CohensD", "pointEstimate": 0.31, "estimateSource": {"@id": NS + "computedFromStats"}})
        del _estimate(inv)["standardError"], _estimate(inv)["confidenceIntervalLower"], _estimate(inv)["confidenceIntervalUpper"]
        for observation in _observations(inv):
            observation["se"] = observation.pop("sd")

    def from_events(inv: dict) -> None:
        _ratio_computed_without_events(inv)
        for observation, events in zip(_observations(inv), (12, 7)):
            observation["events"] = events

    assert problems(broken(from_se), shapes, ontology) == ""
    assert problems(broken(from_events), shapes, ontology) == ""


def test_every_metric_is_a_target_of_the_estimate_shape(shapes: Graph, ontology: Graph) -> None:
    """shacl-engine does not follow rdfs:subClassOf, so each metric is named."""
    from rdflib import RDFS, URIRef
    from rdflib.namespace import SH

    estimate = URIRef(NS + "EffectEstimate")
    metrics = set(ontology.transitive_subjects(RDFS.subClassOf, estimate))
    targets = set(shapes.objects(URIRef("https://vocab.evidence-repository.org/shapes/EffectEstimateShape"), SH.targetClass))
    assert metrics <= targets
