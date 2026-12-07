"""Checks that keep the core model reliable for its consumers."""

from rdflib import OWL, RDF, RDFS, SKOS, Graph, URIRef

from conftest import NS, ROOT


def core_terms(graph: Graph) -> set[str]:
    """Every term in the core namespace that the graph describes."""
    return {str(s) for s in graph.subjects() if isinstance(s, URIRef) and str(s).startswith(NS)}


def test_every_core_term_used_is_defined(ontology: Graph) -> None:
    used = {
        str(term)
        for triple in ontology
        for term in triple[1:]
        if isinstance(term, URIRef) and str(term).startswith(NS)
    }
    assert used - core_terms(ontology) == set()


def test_every_term_has_a_label(ontology: Graph) -> None:
    unlabelled = {
        term
        for term in core_terms(ontology)
        if not (URIRef(term), RDFS.label, None) in ontology
        and not (URIRef(term), SKOS.prefLabel, None) in ontology
    }
    assert unlabelled == set()


def removed_terms() -> set[str]:
    lines = (ROOT / "tests" / "removed-terms.txt").read_text().splitlines()
    return {line.split("\t")[0] for line in lines if line and not line.startswith("#")}


def test_no_released_term_disappears_unrecorded(ontology: Graph) -> None:
    """A major version may remove terms, but only on the record: every term
    version 1 released is either still defined or listed as removed."""
    released = set((ROOT / "tests" / "released-terms.txt").read_text().split())
    assert released - core_terms(ontology) - removed_terms() == set()


def test_a_removed_term_is_never_defined_again(ontology: Graph) -> None:
    """An IRI keeps the meaning it was released with. Old records stay
    readable against the version they were written for, and a removed name
    cannot come back meaning something else."""
    assert removed_terms() & core_terms(ontology) == set()


def test_nothing_is_deprecated(ontology: Graph) -> None:
    """Version 2 is a clean break: terms are removed, not left deprecated."""
    assert set(ontology.subjects(OWL.deprecated, None)) == set()


def test_version_is_declared(ontology: Graph) -> None:
    assert (URIRef(NS), RDF.type, OWL.Ontology) in ontology
    assert (URIRef(NS), OWL.versionInfo, None) in ontology


# --- Version 2: Observation-centred model, added without breaking version 1 ---

EVREPO = lambda name: URIRef(NS + name)  # noqa: E731


def domain_classes(graph: Graph, prop: URIRef) -> set[URIRef]:
    from rdflib.collection import Collection

    classes: set[URIRef] = set()
    for domain in graph.objects(prop, RDFS.domain):
        if isinstance(domain, URIRef):
            classes.add(domain)
        for union in graph.objects(domain, OWL.unionOf):
            classes.update(Collection(graph, union))
    return classes


def test_observation_model_classes_exist(ontology: Graph) -> None:
    for name in ("Arm", "Observation", "Adjustment"):
        assert (EVREPO(name), RDF.type, OWL.Class) in ontology, name


def test_an_observation_says_what_it_measures(ontology: Graph) -> None:
    assert domain_classes(ontology, EVREPO("measures")) == {EVREPO("Observation")}
    assert (EVREPO("measures"), RDFS.range, EVREPO("Variable")) in ontology


def test_an_outcome_is_a_variable(ontology: Graph) -> None:
    """Variable is the neutral class for anything measured. Outcome stays, as
    a kind of Variable, for domain vocabularies that code outcomes."""
    assert (EVREPO("Outcome"), RDFS.subClassOf, EVREPO("Variable")) in ontology
    assert (EVREPO("Outcome"), OWL.deprecated, None) not in ontology


def test_the_comparator_is_one_of_the_compared(ontology: Graph) -> None:
    assert (EVREPO("comparator"), RDFS.subPropertyOf, EVREPO("compares")) in ontology


def test_measures_is_one_way_of_concerning_a_variable(ontology: Graph) -> None:
    """concerns is the general link to a Variable. measures is the specific
    case of a measurement; a qualitative Observation, or a Finding, uses
    concerns directly."""
    assert domain_classes(ontology, EVREPO("concerns")) == {EVREPO("Observation"), EVREPO("Finding")}
    assert (EVREPO("concerns"), RDFS.range, EVREPO("Variable")) in ontology
    assert (EVREPO("measures"), RDFS.subPropertyOf, EVREPO("concerns")) in ontology


# --- Counts at study, Arm and Observation level ---


def test_when_is_a_time_point_on_the_observation(ontology: Graph) -> None:
    """A TimePoint is described once and shared, so two Observations are at
    the same time when they point at the same one, not when two pieces of
    text happen to match."""
    assert (EVREPO("TimePoint"), RDF.type, OWL.Class) in ontology
    assert domain_classes(ontology, EVREPO("hasTimePoint")) == {EVREPO("Observation")}
    assert (EVREPO("hasTimePoint"), RDFS.range, EVREPO("TimePoint")) in ontology


def test_where_can_be_stated_for_a_study_an_arm_or_an_observation(ontology: Graph) -> None:
    assert domain_classes(ontology, EVREPO("hasSetting")) == {
        EVREPO("Investigation"), EVREPO("Arm"), EVREPO("Observation")}
    assert (EVREPO("hasSetting"), RDFS.range, EVREPO("Setting")) in ontology
    assert ontology.value(EVREPO("hasSetting"), EVREPO("allowMultiple")), "a study may be in several Settings"


def test_a_time_point_may_say_which_one_it_follows(ontology: Graph) -> None:
    """Order is a statement the paper makes, week 8 after week 0, so it is a
    link between TimePoints and not a number. A time whose place is not known
    has no link."""
    assert domain_classes(ontology, EVREPO("follows")) == {EVREPO("TimePoint")}
    assert (EVREPO("follows"), RDFS.range, EVREPO("TimePoint")) in ontology
    assert not ontology.value(EVREPO("follows"), EVREPO("allowMultiple")), "one predecessor only"


def test_an_adjustment_can_say_whose_make_up_it_adjusts_for(ontology: Graph) -> None:
    """Papers often say only that an estimate was adjusted for the population."""
    assert domain_classes(ontology, EVREPO("informedBy")) == {EVREPO("Adjustment")}
    assert (EVREPO("informedBy"), RDFS.range, EVREPO("Population")) in ontology


def test_there_is_no_context(ontology: Graph) -> None:
    """Context had come to hold only a time and a link to a place. Both are
    stated directly. Context and hasContext were released in version 1 with
    another meaning, so they are recorded as removed."""
    gone = {"Context", "hasContext", "timePoint"}
    assert not gone & {term[len(NS):] for term in core_terms(ontology)}
    assert {NS + "Context", NS + "hasContext"} <= removed_terms()


def test_an_observation_belongs_to_an_arm_or_to_the_study(ontology: Graph) -> None:
    """A result about everyone in the study, or about no group of units at
    all, is an Observation on the Investigation and not on a made-up Arm."""
    assert domain_classes(ontology, EVREPO("hasObservation")) == {EVREPO("Investigation"), EVREPO("Arm")}


def test_a_count_can_be_stated_for_a_study_an_arm_or_an_observation(ontology: Graph) -> None:
    """A paper's counts are recorded at the level it reports them."""
    assert domain_classes(ontology, EVREPO("n")) == {EVREPO("Investigation"), EVREPO("Arm"), EVREPO("Observation")}


# --- Describing a Finding: what it says, and what kind of comparison it is ---


def test_comparison_type_is_a_coded_field_on_a_finding(ontology: Graph) -> None:
    assert domain_classes(ontology, EVREPO("comparisonType")) == {EVREPO("Finding")}
    types = set(ontology.subjects(SKOS.inScheme, EVREPO("ComparisonTypeScheme")))
    assert EVREPO("differenceInDifferences") in types
    for concept in types:
        assert (concept, SKOS.definition, None) in ontology, concept


def test_a_finding_can_compare_findings(ontology: Graph) -> None:
    """Needed where the things compared are themselves comparisons, such as
    the change in one Arm against the change in another."""
    from rdflib.collection import Collection

    ranges = set()
    for rng in ontology.objects(EVREPO("compares"), RDFS.range):
        for union in ontology.objects(rng, OWL.unionOf):
            ranges.update(Collection(ontology, union))
    assert ranges == {EVREPO("Observation"), EVREPO("Finding"), EVREPO("Benchmark")}
    comparator_ranges = set()
    for rng in ontology.objects(EVREPO("comparator"), RDFS.range):
        for union in ontology.objects(rng, OWL.unionOf):
            comparator_ranges.update(Collection(ontology, union))
    assert comparator_ranges == ranges
    assert (EVREPO("comparator"), RDFS.subPropertyOf, EVREPO("compares")) in ontology


# --- Test results: the hypothesis tests a paper reports ---


def test_a_hypothesis_test_attaches_to_a_finding_or_an_estimate(ontology: Graph) -> None:
    assert (EVREPO("HypothesisTest"), RDF.type, OWL.Class) in ontology
    assert domain_classes(ontology, EVREPO("hasHypothesisTest")) == {EVREPO("Finding"), EVREPO("EffectEstimate")}


def test_p_value_comparator_is_a_closed_set(ontology: Graph) -> None:
    from rdflib.collection import Collection

    members = next(ontology.objects(EVREPO("PValueComparator"), OWL.oneOf))
    assert set(Collection(ontology, members)) == {EVREPO("equalTo"), EVREPO("lessThan"), EVREPO("greaterThan")}


TEST_KINDS = {
    "TTest": {"OneSampleTTest", "PairedTTest", "TwoSampleTTest", "WelchTTest"},
    "FTest": {"Anova"},
    "ChiSquaredTest": {"McNemarTest", "KruskalWallisTest", "LogRankTest"},
    "ZTest": set(),
}
OTHER_TESTS = {"FisherExactTest", "MannWhitneyUTest", "WilcoxonSignedRankTest", "WaldTest"}


def test_tests_are_classes_grouped_by_the_statistic_they_report(ontology: Graph) -> None:
    """Which test was used is the node's type. The tests that report a t, F,
    chi-squared or z statistic sit under a class for that kind."""
    children = lambda cls: {str(c)[len(NS):] for c in ontology.subjects(RDFS.subClassOf, EVREPO(cls))}  # noqa: E731
    assert children("HypothesisTest") == set(TEST_KINDS) | OTHER_TESTS
    for kind, tests in TEST_KINDS.items():
        assert children(kind) == tests, kind


def test_every_kind_of_test_points_to_an_obo_term(ontology: Graph) -> None:
    """The classes are our own, each tied to STATO or OBI for meaning."""
    named = set(TEST_KINDS) | OTHER_TESTS | {test for tests in TEST_KINDS.values() for test in tests}
    for name in named:
        assert (EVREPO(name), RDF.type, OWL.Class) in ontology, name
        assert any(str(o).startswith("http://purl.obolibrary.org/obo/")
                   for o in ontology.objects(EVREPO(name), RDFS.seeAlso)), name


def test_the_test_used_is_not_also_a_concept(ontology: Graph) -> None:
    assert not {"testType", "StatisticalTestScheme", "StatisticalTestConcept", "TestResult", "hasTestResult"} & {
        term[len(NS):] for term in core_terms(ontology)}


def test_only_an_f_test_has_a_second_degrees_of_freedom(ontology: Graph) -> None:
    assert domain_classes(ontology, EVREPO("denominatorDegreesOfFreedom")) == {EVREPO("FTest")}


def test_a_benchmark_holds_the_fixed_value(ontology: Graph) -> None:
    assert (EVREPO("Benchmark"), RDF.type, OWL.Class) in ontology
    assert domain_classes(ontology, EVREPO("comparatorValue")) == {EVREPO("Benchmark")}


DICHOTOMOUS = {"events", "percentage"}
CONTINUOUS = {"mean", "sd", "se", "median", "lowerQuartile", "upperQuartile", "minimum", "maximum"}


def test_an_observation_is_dichotomous_or_continuous(ontology: Graph) -> None:
    """Experiment. What numbers an Observation may hold follows from the kind
    of measure: a count of those with the outcome, or a summary of a quantity.
    One that reports no number, or a number of neither kind, is a plain
    Observation."""
    kinds = {str(c)[len(NS):] for c in ontology.subjects(RDFS.subClassOf, EVREPO("Observation"))}
    assert kinds == {"DichotomousObservation", "ContinuousObservation"}
    for prop in DICHOTOMOUS:
        assert domain_classes(ontology, EVREPO(prop)) == {EVREPO("DichotomousObservation")}, prop
    for prop in CONTINUOUS:
        assert domain_classes(ontology, EVREPO(prop)) == {EVREPO("ContinuousObservation")}, prop
    assert EVREPO("Observation") in domain_classes(ontology, EVREPO("n"))
    for prop in ("confidenceIntervalLower", "confidenceIntervalUpper", "confidenceLevel"):
        assert EVREPO("Observation") in domain_classes(ontology, EVREPO(prop)), prop


def test_intervention_and_exposure_are_the_two_study_factors(ontology: Graph) -> None:
    """One light parent for what sets an Arm apart, and no more. StudyFactor
    has no parent of its own, and an Intervention is a StudyFactor and nothing
    else: it is no longer a kind of version 1's Condition."""
    assert set(ontology.subjects(RDFS.subClassOf, EVREPO("StudyFactor"))) == {EVREPO("Intervention"), EVREPO("Exposure")}
    assert list(ontology.objects(EVREPO("StudyFactor"), RDFS.subClassOf)) == []
    assert list(ontology.objects(EVREPO("Intervention"), RDFS.subClassOf)) == [EVREPO("StudyFactor")]
    assert (EVREPO("Exposure"), OWL.disjointWith, EVREPO("Intervention")) in ontology


def test_an_arm_names_its_study_factors_with_one_property_each(ontology: Graph) -> None:
    """A reader asks for either with hasStudyFactor; a record says which."""
    for prop, cls in (("hasIntervention", "Intervention"), ("hasExposure", "Exposure")):
        assert list(ontology.objects(EVREPO(prop), RDFS.subPropertyOf)) == [EVREPO("hasStudyFactor")], prop
        assert domain_classes(ontology, EVREPO(prop)) == {EVREPO("Arm")}, prop
        assert ontology.value(EVREPO(prop), RDFS.range) == EVREPO(cls), prop
    assert domain_classes(ontology, EVREPO("hasStudyFactor")) == {EVREPO("Arm")}
    assert ontology.value(EVREPO("hasStudyFactor"), RDFS.range) == EVREPO("StudyFactor")


def test_an_interval_can_state_its_level_wherever_it_sits(ontology: Graph) -> None:
    """An interval without its level could be 90% or 95%."""
    for bound in ("confidenceIntervalLower", "confidenceIntervalUpper"):
        assert domain_classes(ontology, EVREPO("confidenceLevel")) == domain_classes(ontology, EVREPO(bound))


def test_a_variable_can_state_its_unit(ontology: Graph) -> None:
    """Two studies may record the same thing in different units, so the unit
    sits on the study's own Variable."""
    assert domain_classes(ontology, EVREPO("measurementUnit")) == {EVREPO("Variable")}
    assert (EVREPO("measurementUnit"), RDFS.range, URIRef("http://www.w3.org/2001/XMLSchema#string")) in ontology


def test_a_variable_can_say_which_direction_is_better(ontology: Graph) -> None:
    """Not the direction of an effect: which way the measure itself runs."""
    assert domain_classes(ontology, EVREPO("desirableDirection")) == {EVREPO("Variable")}
    assert (EVREPO("desirableDirection"), RDFS.range, EVREPO("DesirableDirectionConcept")) in ontology
    assert (EVREPO("DesirableDirectionConcept"), RDFS.subClassOf, SKOS.Concept) in ontology
    directions = set(ontology.subjects(SKOS.inScheme, EVREPO("DesirableDirectionScheme")))
    assert directions == {EVREPO("higherIsBetter"), EVREPO("lowerIsBetter"), EVREPO("neitherIsBetter")}
    for direction in directions:
        assert (direction, RDF.type, EVREPO("DesirableDirectionConcept")) in ontology, direction
        assert (direction, SKOS.definition, None) in ontology, direction
        assert (EVREPO("DesirableDirectionScheme"), SKOS.hasTopConcept, direction) in ontology, direction


def test_what_a_study_measured_or_studied_can_point_at_a_shared_concept(ontology: Graph) -> None:
    """A study's Variable is its own. The concept that joins it to other
    studies' Variables lives in a domain vocabulary, and this is the link.
    The same goes for what sets an Arm apart."""
    assert domain_classes(ontology, EVREPO("sharedConcept")) == {EVREPO("Variable"), EVREPO("StudyFactor")}
    assert (EVREPO("sharedConcept"), RDFS.range, SKOS.Concept) in ontology
    assert (EVREPO("sharedConcept"), EVREPO("allowMultiple"), None) in ontology
