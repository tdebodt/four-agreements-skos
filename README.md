# The Four Agreements — SKOS Controlled Vocabulary

A SKOS/Turtle controlled vocabulary covering the principal concepts of
Don Miguel Ruiz's *The Four Agreements: A Practical Guide to Personal
Freedom* (Amber-Allen, 1997), grounded in the Toltec wisdom tradition.

## Contents

- [`four-agreements.ttl`](./four-agreements.ttl) — the vocabulary in
  Turtle syntax, ready for any SKOS-aware tool (Protégé, Skosmos,
  VocBench, rdflib, …).

## At a glance

- **5 top concepts**: `FourAgreements`, `ToltecWisdom`,
  `DreamOfThePlanet`, `MentalAntagonists`, `PathToPersonalFreedom`
- **58 concepts** with formal `skos:definition`, illustrative
  `skos:example`s, and English/Spanish `skos:altLabel`s
- Hierarchical `skos:broader` / `skos:narrower` relationships and
  cross-cutting `skos:related` links
- **9 collections**, including two `skos:OrderedCollection`s for the
  four agreements and the three Toltec masteries

## Validate

```sh
python3 -c "from rdflib import Graph; g = Graph(); g.parse('four-agreements.ttl', format='turtle'); print(len(g), 'triples')"
```

## Source

Ruiz, Don Miguel. *The Four Agreements: A Practical Guide to Personal
Freedom*. Amber-Allen Publishing, 1997.

The vocabulary is a structured representation of concepts found in the
book; it is not a substitute for reading the book itself.
