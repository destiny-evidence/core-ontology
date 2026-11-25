"""The SHACL shapes accept every example and reject the mistakes they exist to catch.

The shapes also drive the record builder in form/, so a shape that is wrong
here produces a wrong form there."""

import copy
import json

import pytest
from pyshacl import validate
from rdflib import Graph

from conftest import NS, ROOT

EXAMPLES = sorted((ROOT / "examples").glob("*.jsonld"))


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


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_example_conforms(path, shapes: Graph, ontology: Graph) -> None:
    record = Graph().parse(path, format="json-ld")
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
    inv["hasFinding"]["referenceObservation"] = {"@id": "_:music_other"}


def _change_over_time_without_reference(inv: dict) -> None:
    inv["hasFinding"]["comparisonType"] = {"@id": NS + "changeOverTime"}


def _reference_not_compared(inv: dict) -> None:
    extra = {"@id": "_:control_other", "@type": "Observation", "measures": {"@id": "_:isf"}}
    inv["hasArm"][1]["hasObservation"] = [inv["hasArm"][1]["hasObservation"], extra]
    inv["hasFinding"]["referenceObservation"] = {"@id": "_:control_other"}


def _concerns_something_unmeasured(inv: dict) -> None:
    inv["hasFinding"]["concerns"] = {"@type": "Outcome", "name": "Something else"}


def _observation_larger_than_arm(inv: dict) -> None:
    inv["hasArm"][0]["n"] = 10


def _population_part_of_itself(inv: dict) -> None:
    inv["hasPopulation"] = {"@id": "_:all", "@type": "Population", "name": "Pupils", "subPopulationOf": {"@id": "_:all"}}


def _arm_population_not_part_of_the_study(inv: dict) -> None:
    inv["hasPopulation"] = {"@type": "Population", "name": "Kindergarten pupils"}
    inv["hasArm"][0]["hasPopulation"] = {"@type": "Population", "name": "Pupils given music therapy"}


def _observation_population_not_part_of_the_arm(inv: dict) -> None:
    inv["hasArm"][0]["hasPopulation"] = {"@type": "Population", "name": "Pupils given music therapy"}
    inv["hasArm"][0]["hasObservation"]["hasPopulation"] = {"@type": "Population", "name": "Pupils tested"}


def _negative_sd(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["sd"] = -1


def _text_for_a_number(inv: dict) -> None:
    inv["hasArm"][0]["hasObservation"]["mean"] = "about fourteen"


def _unknown_metric(inv: dict) -> None:
    inv["hasFinding"]["hasEffectEstimate"]["effectSizeMetric"] = {"@id": NS + "betweenGroups"}


def _no_arms(inv: dict) -> None:
    del inv["hasArm"], inv["hasFinding"]


MISTAKES = {
    _one_observation: "compares at least two things",
    _same_arm_for_between_groups: "from at least two Arms",
    _change_over_time_without_reference: "change-over-time Finding",
    _reference_not_compared: "reference must be one of the things",
    _concerns_something_unmeasured: "may only concern a Variable",
    _observation_larger_than_arm: "cannot count more units than its Arm",
    _population_part_of_itself: "cannot be part of itself",
    _arm_population_not_part_of_the_study: "the study's Population or part of it",
    _observation_population_not_part_of_the_arm: "its Arm's Population or part of it",
    _negative_sd: "MinInclusiveConstraintComponent",
    _text_for_a_number: "OrConstraintComponent",
    _unknown_metric: "ClassConstraintComponent",
    _no_arms: "MinCountConstraintComponent",
}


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
