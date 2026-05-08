#!/usr/bin/env python3
"""Validate four-agreements.ttl against the v2 design invariants.

Exits 0 on success, 1 on any invariant failure.
"""
from __future__ import annotations
import sys
from pathlib import Path
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, SKOS, DCTERMS, OWL

TTL_PATH = Path(__file__).parent / "four-agreements.ttl"
NS = "https://tdebodt.github.io/four-agreements-skos/ns#"
FA = lambda frag: URIRef(NS + frag)
SCHEME = FA("Schema")

EXPECTED_TOP_CONCEPTS = {
    "FondementsTolteques",
    "LesCinqAccords",
    "ConditionnementDeLEsprit",
    "VoieDeLaLibertePersonnelle",
}

EXPECTED_TOTAL_CONCEPTS = 78
EXAMPLE_COVERAGE_THRESHOLD = 0.90
MAX_TOTAL_ENTITIES = 100
DEFINITION_MIN_WORDS = 15
DEFINITION_MAX_WORDS = 60

POLYHIERARCHY = {
    "Parole":         {"LesCinqAccords", "FondementsTolteques"},
    "Impeccabilite":  {"LesCinqAccords", "VoieDeLaLibertePersonnelle"},
    "TroisMaitrises": {"FondementsTolteques", "VoieDeLaLibertePersonnelle"},
}

EXPECTED_ORDERED_COLLECTIONS = {
    "LesCinqAccordsCollection",
    "TroisMaitrisesCollection",
}
EXPECTED_UNORDERED_COLLECTIONS = {
    "ConceptsCosmologiquesToltequesCollection",
    "ConceptsDuReveCollection",
    "AdversairesInterieursCollection",
    "ParolesEtMagieCollection",
}


class ValidationError(Exception):
    pass


def fragment(uri: URIRef) -> str:
    return str(uri).removeprefix(NS)


def load_graph() -> Graph:
    g = Graph()
    g.parse(TTL_PATH, format="turtle")
    return g


def main() -> int:
    g = load_graph()
    print(f"✓ parsed {len(g)} triples")

    failures: list[str] = []
    for check in CHECKS:
        try:
            check(g)
        except ValidationError as e:
            failures.append(f"{check.__name__}: {e}")

    if failures:
        for f in failures:
            print(f"✗ {f}")
        return 1

    print("ALL CHECKS PASSED")
    return 0


CHECKS: list = []  # filled in by Task 2


if __name__ == "__main__":
    sys.exit(main())
