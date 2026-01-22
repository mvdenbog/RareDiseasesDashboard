from pronto import Ontology
import json

hp = Ontology("data/raw/hp.obo", encoding="utf-8")

terms = {}

for term in hp.terms():
    if term.name:
        terms[term.id] = {
            "name": term.name,
            "definition": term.definition,
            "synonyms": [s.description for s in term.synonyms]
        }

with open("data/processed/hpo_terms.json", "w") as f:
    json.dump(terms, f, indent=2)

