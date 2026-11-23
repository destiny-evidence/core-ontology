"""Checks that keep the core ontology reliable for its consumers."""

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


def test_no_released_term_has_been_removed(ontology: Graph) -> None:
    """Terms are deprecated, never deleted: existing records must stay readable."""
    released = set((ROOT / "tests" / "released-terms.txt").read_text().split())
    assert released - core_terms(ontology) == set()


def test_deprecated_terms_say_so_in_their_comment(ontology: Graph) -> None:
    for term in ontology.subjects(OWL.deprecated, None):
        comments = " ".join(str(c) for c in ontology.objects(term, RDFS.comment))
        assert "Deprecated" in comments, term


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


def test_version_1_results_are_still_observations(ontology: Graph) -> None:
    """ObservedResult is kept as a deprecated kind of Observation, so the
    statistics properties (now on Observation) still apply to old records."""
    assert (EVREPO("ObservedResult"), RDFS.subClassOf, EVREPO("Observation")) in ontology
    assert (EVREPO("ObservedResult"), OWL.deprecated, None) in ontology
    assert domain_classes(ontology, EVREPO("mean")) == {EVREPO("Observation")}


def test_has_outcome_is_left_as_version_1_had_it(ontology: Graph) -> None:
    """hasOutcome is not stretched to cover Observations. It keeps its
    version 1 domain and is deprecated in favour of measures."""
    assert domain_classes(ontology, EVREPO("hasOutcome")) == {EVREPO("Finding")}
    assert (EVREPO("hasOutcome"), OWL.deprecated, None) in ontology


def test_an_observation_says_what_it_measures(ontology: Graph) -> None:
    assert domain_classes(ontology, EVREPO("measures")) == {EVREPO("Observation")}
    assert (EVREPO("measures"), RDFS.range, EVREPO("Variable")) in ontology


def test_an_outcome_is_a_variable(ontology: Graph) -> None:
    """Variable is the neutral class for anything measured. Outcome stays, as
    a kind of Variable, so version 1 records and domain vocabularies that
    build on Outcome remain valid."""
    assert (EVREPO("Outcome"), RDFS.subClassOf, EVREPO("Variable")) in ontology
    assert (EVREPO("Outcome"), OWL.deprecated, None) not in ontology
    for prop in ("name", "description"):
        domain = domain_classes(ontology, EVREPO(prop))
        assert EVREPO("Variable") in domain
        # Listing Outcome as well would be redundant: every Outcome is a Variable.
        assert EVREPO("Outcome") not in domain


def test_the_comparator_is_one_of_the_compared(ontology: Graph) -> None:
    assert (EVREPO("comparator"), RDFS.subPropertyOf, EVREPO("compares")) in ontology


def test_compared_to_keeps_its_version_1_meaning(ontology: Graph) -> None:
    assert (EVREPO("comparedTo"), RDFS.range, EVREPO("Condition")) in ontology
    assert (EVREPO("comparedTo"), OWL.deprecated, None) in ontology


def test_measures_is_one_way_of_concerning_a_variable(ontology: Graph) -> None:
    """concerns is the general link to a Variable. measures is the specific
    case of a measurement; a qualitative Observation, or a Finding, uses
    concerns directly."""
    assert domain_classes(ontology, EVREPO("concerns")) == {EVREPO("Observation"), EVREPO("Finding")}
    assert (EVREPO("concerns"), RDFS.range, EVREPO("Variable")) in ontology
    assert (EVREPO("measures"), RDFS.subPropertyOf, EVREPO("concerns")) in ontology
    assert (EVREPO("hasOutcome"), RDFS.subPropertyOf, EVREPO("concerns")) in ontology


# --- Counts at study, Arm and Observation level ---


def test_context_is_left_as_it_was(ontology: Graph) -> None:
    """This change is about counts only. Where a Context can be stated is not touched."""
    assert domain_classes(ontology, EVREPO("hasContext")) == {EVREPO("Finding"), EVREPO("Observation")}


def test_a_count_can_be_stated_for_a_study_an_arm_or_an_observation(ontology: Graph) -> None:
    """A paper's counts are recorded at the level it reports them."""
    assert domain_classes(ontology, EVREPO("n")) == {EVREPO("Investigation"), EVREPO("Arm"), EVREPO("Observation")}


# --- Describing a Finding: what it says, and what kind of comparison it is ---


def test_a_finding_can_be_named_described_and_evidenced(ontology: Graph) -> None:
    """description is the coder's wording; supportingText is the verbatim source."""
    for prop in ("name", "description", "supportingText", "codedBy", "sourceLocation"):
        assert EVREPO("Finding") in domain_classes(ontology, EVREPO(prop)), prop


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
    assert ranges == {EVREPO("Observation"), EVREPO("Finding")}
    comparator_ranges = set()
    for rng in ontology.objects(EVREPO("comparator"), RDFS.range):
        for union in ontology.objects(rng, OWL.unionOf):
            comparator_ranges.update(Collection(ontology, union))
    assert comparator_ranges == ranges
    assert (EVREPO("comparator"), RDFS.subPropertyOf, EVREPO("compares")) in ontology


# --- Test results: the hypothesis tests a paper reports ---


def test_a_test_result_attaches_to_a_finding_or_an_estimate(ontology: Graph) -> None:
    assert (EVREPO("TestResult"), RDF.type, OWL.Class) in ontology
    assert domain_classes(ontology, EVREPO("hasTestResult")) == {EVREPO("Finding"), EVREPO("EffectEstimate")}


def test_p_value_comparator_is_a_closed_set(ontology: Graph) -> None:
    from rdflib.collection import Collection

    members = next(ontology.objects(EVREPO("PValueComparator"), OWL.oneOf))
    assert set(Collection(ontology, members)) == {EVREPO("equalTo"), EVREPO("lessThan"), EVREPO("greaterThan")}


def test_every_statistical_test_maps_to_an_obo_term(ontology: Graph) -> None:
    """Our test types are our own concepts, each tied to STATO or OBI for meaning."""
    tests = set(ontology.subjects(SKOS.inScheme, EVREPO("StatisticalTestScheme")))
    assert len(tests) >= 10
    for concept in tests:
        matches = set(ontology.objects(concept, SKOS.exactMatch)) | set(ontology.objects(concept, SKOS.closeMatch))
        assert any(str(m).startswith("http://purl.obolibrary.org/obo/") for m in matches), concept


def test_provenance_applies_to_test_results(ontology: Graph) -> None:
    for prop in ("supportingText", "codedBy", "sourceLocation", "name"):
        assert EVREPO("TestResult") in domain_classes(ontology, EVREPO(prop)), prop
