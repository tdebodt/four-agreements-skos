# Vocabulaire SKOS des Cinq Accords toltèques

Vocabulaire SKOS / Turtle couvrant les concepts principaux du corpus
toltèque de Don Miguel Ruiz : *Les Quatre Accords toltèques* (1997),
*La Maîtrise de l'amour* (1999), *La Voix de la connaissance* (2004)
et *Le Cinquième Accord* (2010).

## Contenu

- [`four-agreements.ttl`](./four-agreements.ttl) — le vocabulaire en
  syntaxe Turtle, prêt pour tout outil compatible SKOS (Protégé,
  Skosmos, VocBench, rdflib, …).
- [`validate.py`](./validate.py) — script de validation locale qui
  vérifie toutes les invariants structurels.

## Vue d'ensemble

- **4 concepts de tête** : `FondementsTolteques`, `LesCinqAccords`,
  `ConditionnementDeLEsprit`, `VoieDeLaLibertePersonnelle`.
- **78 concepts** au total, chacun avec définition formelle (FR + EN),
  exemples illustratifs et étiquettes alternatives.
- **Trilingue** : français (langue principale), anglais et espagnol
  (lorsque le terme existe naturellement dans le corpus de Ruiz).
- **3 sites de polyhiérarchie** : `Parole`, `Impeccabilite`,
  `TroisMaitrises`.
- **6 collections** : 2 ordonnées + 4 thématiques.

## Validation

```sh
pip install -r requirements.txt
python3 validate.py
```

La sortie attendue se termine par `ALL CHECKS PASSED`.

## Source

Ruiz, Don Miguel. *Les Quatre Accords toltèques*. Éditions Jouvence,
1999 (édition originale : Amber-Allen Publishing, 1997).

Le vocabulaire est une représentation structurée des concepts de
l'œuvre de Ruiz ; il ne se substitue pas à la lecture des livres
eux-mêmes.
