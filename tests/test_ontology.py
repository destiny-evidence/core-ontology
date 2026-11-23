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
