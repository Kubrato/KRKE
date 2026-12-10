"""Step 8: reasoner tests with HermiT (through owlready2; needs Java).

XD testing has three kinds of tests. This script does two of them:
  1. Inference test: the ontology + our data must be CONSISTENT, and the reasoner
     must infer the facts we expect (e.g. Yazılıkaya is part of Turkey).
  2. Error provocation: we add one wrong fact at a time (the negative CQs N1, N2,
     N3, N5). The reasoner MUST find an inconsistency each time.
The third kind (CQ verification with SPARQL) is in scripts/run_queries.py.

Run:  .venv/bin/python scripts/check_reasoner.py
"""
import sys
import tempfile
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import OWL

import owlready2
from owlready2 import OwlReadyInconsistentOntologyError, get_ontology, sync_reasoner, World

ROOT = Path(__file__).resolve().parent.parent
FT = "https://github.com/Kubrato/KRKE/ontology/folktales#"
D = "https://github.com/Kubrato/KRKE/data/"

# Wrong facts, written in Turtle. Each one must make the graph inconsistent.
PROVOCATIONS = {
    "N1 – a tale from two countries (fromCountry is functional)":
        f"<{D}tale/Aschenputtel> <{FT}fromCountry> <{FT}Italy> .",
    "N2 – something is both a Character and a Place (disjoint)":
        f"<{D}character/Aschenputtel_heroine> a <{FT}StoryPlace> .",
    "N3 – a tale is also a tale type (disjoint; avoids the 'version = subclass' anti-pattern)":
        f"<{D}tale/KulKedisi> a <{FT}TaleType> .",
    "N5 – a tale is a version of itself (isVersionOf is irreflexive / domain-range clash)":
        f"<{D}tale/IssunBoshi> <{FT}isVersionOf> <{D}tale/IssunBoshi> .",
    "Extra – a character in two tales (appearsIn is functional)":
        f"<{D}tale/Rapunzel> <{FT}hasCharacter> <{D}character/Aschenputtel_heroine> .",
    "Extra – an animal that is also a supernatural being (disjoint)":
        f"<{D}character/KulKedisi_cow> a <{FT}SupernaturalBeing> .",
}


def merged_graph(extra_ttl=""):
    g = Graph()
    g.parse(ROOT / "ontology/folktales.ttl")
    g.parse(ROOT / "data/kg.ttl")
    g.remove((None, OWL.imports, None))  # both files are already loaded
    if extra_ttl:
        g.parse(data=extra_ttl, format="turtle")
    return g


def reason(g):
    """Return (consistent?, world) after running HermiT."""
    tmp = Path(tempfile.mkdtemp()) / "all.nt"
    g.serialize(tmp, format="nt", encoding="utf-8")
    world = World()
    onto = world.get_ontology(tmp.as_uri()).load()
    try:
        with onto:
            sync_reasoner(world, infer_property_values=True, debug=0)
        return True, world
    except OwlReadyInconsistentOntologyError:
        return False, world


def main():
    owlready2.JAVA_EXE = "java"
    ok = True
    print("== 1. Consistency and inference ==")
    consistent, world = reason(merged_graph())
    print("Ontology + data consistent:", "PASS" if consistent else "FAIL")
    ok &= consistent
    if consistent:
        yaz = world[f"{D}place/Yazilikaya"]
        parts = {p.iri for p in getattr(yaz, "isPartOf", [])}
        test = f"{FT}Turkey" in parts
        print("Inferred: Yazılıkaya isPartOf Turkey (transitive):", "PASS" if test else "FAIL")
        ok &= test
        cow = world[f"{D}character/KulKedisi_cow"]
        tale = getattr(cow, "appearsIn", None)
        test = tale is not None and tale.iri.endswith("tale/KulKedisi")
        print("Inferred: the cow appearsIn Kül kedisi (inverse of hasCharacter):", "PASS" if test else "FAIL")
        ok &= test
        ttv = world[f"{D}type/ATU510A"]
        corr = {t.iri for t in getattr(ttv, "correspondsTo", [])}
        test = f"{D}type/TTV60" in corr
        print("Inferred: ATU 510A correspondsTo TTV 60 (symmetric):", "PASS" if test else "FAIL")
        ok &= test

    print("\n== 2. Error provocation (each must be INCONSISTENT) ==")
    for name, ttl in PROVOCATIONS.items():
        consistent, _ = reason(merged_graph(ttl))
        res = "PASS (inconsistency found)" if not consistent else "FAIL (not detected)"
        ok &= not consistent
        print(f"{name}: {res}")

    print("\nALL REASONER TESTS PASSED" if ok else "\nSOME REASONER TESTS FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
