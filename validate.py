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


def check_scheme(g: Graph) -> None:
    schemes = list(g.subjects(RDF.type, SKOS.ConceptScheme))
    if schemes != [SCHEME]:
        raise ValidationError(f"expected exactly one ConceptScheme {SCHEME}, got {schemes}")
    declared_top = {fragment(o) for o in g.objects(SCHEME, SKOS.hasTopConcept)}
    if declared_top != EXPECTED_TOP_CONCEPTS:
        raise ValidationError(
            f"hasTopConcept mismatch.\n  expected: {sorted(EXPECTED_TOP_CONCEPTS)}\n  got:      {sorted(declared_top)}"
        )
    for frag in EXPECTED_TOP_CONCEPTS:
        if (FA(frag), SKOS.topConceptOf, SCHEME) not in g:
            raise ValidationError(f"{frag} missing skos:topConceptOf {SCHEME}")


def _word_count(s: str) -> int:
    return len(s.split())


def check_concepts(g: Graph) -> None:
    concepts = list(g.subjects(RDF.type, SKOS.Concept))
    for c in concepts:
        frag = fragment(c)
        if (c, SKOS.inScheme, SCHEME) not in g:
            raise ValidationError(f"{frag}: missing skos:inScheme")

        labels_by_lang: dict[str, list[str]] = {}
        for lit in g.objects(c, SKOS.prefLabel):
            if not isinstance(lit, Literal) or lit.language is None:
                raise ValidationError(f"{frag}: prefLabel without language tag: {lit!r}")
            labels_by_lang.setdefault(lit.language, []).append(str(lit))
        for lang in ("fr", "en"):
            if lang not in labels_by_lang:
                raise ValidationError(f"{frag}: missing skos:prefLabel@{lang}")
        for lang, lst in labels_by_lang.items():
            if len(lst) > 1:
                raise ValidationError(f"{frag}: multiple skos:prefLabel@{lang}: {lst}")

        defs_by_lang: dict[str, str] = {}
        for lit in g.objects(c, SKOS.definition):
            if not isinstance(lit, Literal) or lit.language is None:
                raise ValidationError(f"{frag}: definition without language tag")
            defs_by_lang[lit.language] = str(lit)
        for lang in ("fr", "en"):
            if lang not in defs_by_lang:
                raise ValidationError(f"{frag}: missing skos:definition@{lang}")
            wc = _word_count(defs_by_lang[lang])
            if not (DEFINITION_MIN_WORDS <= wc <= DEFINITION_MAX_WORDS):
                raise ValidationError(
                    f"{frag}: definition@{lang} has {wc} words; required {DEFINITION_MIN_WORDS}–{DEFINITION_MAX_WORDS}"
                )

        if not list(g.objects(c, DCTERMS.source)):
            raise ValidationError(f"{frag}: missing dct:source")

        if frag not in EXPECTED_TOP_CONCEPTS:
            broaders = list(g.objects(c, SKOS.broader))
            if not broaders:
                raise ValidationError(f"{frag}: non-top concept missing skos:broader")

        for parent in g.objects(c, SKOS.broader):
            if (parent, SKOS.narrower, c) not in g:
                raise ValidationError(
                    f"asymmetry: {frag} broader {fragment(parent)}, but parent has no narrower edge back"
                )
        for child in g.objects(c, SKOS.narrower):
            if (child, SKOS.broader, c) not in g:
                raise ValidationError(
                    f"asymmetry: {frag} narrower {fragment(child)}, but child has no broader edge back"
                )

    _check_no_orphans_no_cycles(g, concepts)


def _check_no_orphans_no_cycles(g: Graph, concepts: list) -> None:
    tops = {FA(f) for f in EXPECTED_TOP_CONCEPTS}
    for c in concepts:
        if c in tops:
            continue
        seen: set = set()
        stack = [c]
        reached_top = False
        while stack:
            node = stack.pop()
            if node in seen:
                raise ValidationError(f"cycle detected involving {fragment(node)}")
            seen.add(node)
            parents = list(g.objects(node, SKOS.broader))
            if not parents and node not in tops:
                raise ValidationError(f"{fragment(c)}: orphaned (no path to a top concept)")
            for p in parents:
                if p in tops:
                    reached_top = True
                else:
                    stack.append(p)
        if not reached_top:
            raise ValidationError(f"{fragment(c)}: does not transitively reach any top concept")


def check_polyhierarchy(g: Graph) -> None:
    for c in g.subjects(RDF.type, SKOS.Concept):
        frag = fragment(c)
        parents = {fragment(p) for p in g.objects(c, SKOS.broader)}
        if frag in POLYHIERARCHY:
            expected = POLYHIERARCHY[frag]
            if parents != expected:
                raise ValidationError(
                    f"{frag}: polyhierarchy parents mismatch. expected {sorted(expected)}, got {sorted(parents)}"
                )
        else:
            if len(parents) > 1:
                raise ValidationError(
                    f"{frag}: unexpected polyhierarchy ({sorted(parents)}); only Parole, Impeccabilite, TroisMaitrises may have multiple broaders"
                )


def check_quantitative(g: Graph) -> None:
    concepts = list(g.subjects(RDF.type, SKOS.Concept))
    n = len(concepts)
    if n != EXPECTED_TOTAL_CONCEPTS:
        raise ValidationError(f"concept count {n}, expected {EXPECTED_TOTAL_CONCEPTS}")

    with_example = sum(1 for c in concepts if list(g.objects(c, SKOS.example)))
    coverage = with_example / n
    if coverage < EXAMPLE_COVERAGE_THRESHOLD:
        raise ValidationError(
            f"example coverage {coverage:.0%} below threshold {EXAMPLE_COVERAGE_THRESHOLD:.0%} ({with_example}/{n})"
        )

    n_coll = len(list(g.subjects(RDF.type, SKOS.Collection))) + len(
        list(g.subjects(RDF.type, SKOS.OrderedCollection))
    )
    if n + n_coll > MAX_TOTAL_ENTITIES:
        raise ValidationError(
            f"{n} concepts + {n_coll} collections = {n + n_coll} > ceiling {MAX_TOTAL_ENTITIES}"
        )


def check_collections(g: Graph) -> None:
    ordered = {fragment(s) for s in g.subjects(RDF.type, SKOS.OrderedCollection)}
    unordered = {fragment(s) for s in g.subjects(RDF.type, SKOS.Collection)} - ordered
    if ordered != EXPECTED_ORDERED_COLLECTIONS:
        raise ValidationError(
            f"OrderedCollection set mismatch. expected {sorted(EXPECTED_ORDERED_COLLECTIONS)}, got {sorted(ordered)}"
        )
    if unordered != EXPECTED_UNORDERED_COLLECTIONS:
        raise ValidationError(
            f"Collection set mismatch. expected {sorted(EXPECTED_UNORDERED_COLLECTIONS)}, got {sorted(unordered)}"
        )

    declared_concepts = set(g.subjects(RDF.type, SKOS.Concept))

    for ofrag in EXPECTED_ORDERED_COLLECTIONS:
        oc = FA(ofrag)
        lst = list(g.objects(oc, SKOS.memberList))
        if len(lst) != 1:
            raise ValidationError(f"{ofrag}: must have exactly one skos:memberList")
        members = list(_collection_items(g, lst[0]))
        for m in members:
            if m not in declared_concepts:
                raise ValidationError(f"{ofrag}: member {fragment(m)} is not a declared skos:Concept")

    for ufrag in EXPECTED_UNORDERED_COLLECTIONS:
        uc = FA(ufrag)
        members = list(g.objects(uc, SKOS.member))
        if not members:
            raise ValidationError(f"{ufrag}: has no skos:member")
        for m in members:
            if m not in declared_concepts:
                raise ValidationError(f"{ufrag}: member {fragment(m)} is not a declared skos:Concept")


def _collection_items(g: Graph, head):
    while head and head != RDF.nil:
        first = next(iter(g.objects(head, RDF.first)), None)
        if first is not None:
            yield first
        head = next(iter(g.objects(head, RDF.rest)), None)


def check_integrity(g: Graph) -> None:
    for s, _, o in g.triples((None, SKOS.broader, None)):
        if (s, SKOS.related, o) in g:
            raise ValidationError(
                f"SKOS rule violation: {fragment(s)} is both broader and related to {fragment(o)}"
            )
    used = set()
    for p in (SKOS.broader, SKOS.narrower, SKOS.related, SKOS.member):
        for s, _, o in g.triples((None, p, None)):
            used.add(o)
    declared_concepts = set(g.subjects(RDF.type, SKOS.Concept))
    for r in used:
        if str(r).startswith(NS) and r not in declared_concepts and fragment(r) not in EXPECTED_TOP_CONCEPTS:
            if (r, RDF.type, SKOS.Collection) in g or (r, RDF.type, SKOS.OrderedCollection) in g:
                continue
            raise ValidationError(f"reference to undeclared resource: {fragment(r)}")


CHECKS = [
    check_scheme,
    check_concepts,
    check_polyhierarchy,
    check_quantitative,
    check_collections,
    check_integrity,
]


if __name__ == "__main__":
    sys.exit(main())
