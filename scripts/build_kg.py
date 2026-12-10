"""Step 6: build the knowledge graph (data/kg.ttl) from data/raw/tales.yaml.

It also adds facts imported from Wikidata (data/raw/wikidata.json, made by
scripts/fetch_wikidata.py): birth/death years of collectors, DBpedia links,
and Wikidata's own ATU codes (so we can compare them with ours).

Run:  .venv/bin/python scripts/build_kg.py
"""
import json
from pathlib import Path

import yaml
from rdflib import Graph, Literal, Namespace, URIRef, BNode
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD, DCTERMS

ROOT = Path(__file__).resolve().parent.parent
FT = Namespace("https://github.com/Kubrato/KRKE/ontology/folktales#")
D = Namespace("https://github.com/Kubrato/KRKE/data/")
WD = Namespace("http://www.wikidata.org/entity/")
DBR = Namespace("http://dbpedia.org/resource/")
COUNTRIES = {"Germany", "Italy", "Japan", "Turkey"}


def place_uri(pid):
    return FT[pid] if pid in COUNTRIES else D["place/" + pid]


def build():
    data = yaml.safe_load((ROOT / "data/raw/tales.yaml").read_text(encoding="utf-8"))
    wdfile = ROOT / "data/raw/wikidata.json"
    wdinfo = json.loads(wdfile.read_text(encoding="utf-8")) if wdfile.exists() else {}

    g = Graph()
    for p, ns in [("ft", FT), ("d", D), ("wd", WD), ("dbr", DBR), ("skos", SKOS),
                  ("owl", OWL), ("dcterms", DCTERMS)]:
        g.bind(p, ns)

    kg = URIRef("https://github.com/Kubrato/KRKE/data/kg")
    g.add((kg, RDF.type, OWL.Ontology))
    g.add((kg, OWL.imports, URIRef("https://github.com/Kubrato/KRKE/ontology/folktales")))
    g.add((kg, RDFS.label, Literal("One Story, Four Cultures – knowledge graph", lang="en")))

    def link(s, qid, exact=True):
        """Link to Wikidata (and DBpedia, if Wikidata has an English Wikipedia page)."""
        if not qid:
            return
        g.add((s, OWL.sameAs if exact else RDFS.seeAlso, WD[qid]))
        info = wdinfo.get(qid, {})
        if exact and info.get("enwiki"):
            g.add((s, OWL.sameAs, DBR[info["enwiki"].replace(" ", "_")]))

    # ---- tale types ----
    for t in data["types"]:
        s = D["type/" + t["id"]]
        g.add((s, RDF.type, FT.TaleType))
        g.add((s, RDFS.label, Literal(f'{t["index"]} {t["code"]} – {t["label"]}', lang="en")))
        g.add((s, FT.inIndex, FT[t["index"]]))
        g.add((s, FT.typeCode, Literal(t["code"])))
        for c in t.get("corresponds", []):
            g.add((s, FT.correspondsTo, D["type/" + c]))
        if "variants" in t:
            g.add((s, FT.numberOfVariants, Literal(t["variants"], datatype=XSD.integer)))
        if "note" in t:
            g.add((s, FT.note, Literal(t["note"], lang="en")))

    # ---- places ----
    for p in data["places"]:
        s = place_uri(p["id"])
        g.add((s, RDF.type, FT.RealPlace))
        g.add((s, RDFS.label, Literal(p["label"])))
        g.add((s, FT.isPartOf, place_uri(p["partOf"])))
        link(s, p.get("wikidata"))

    # ---- agents ----
    for a in data["agents"]:
        s = D["agent/" + a["id"]]
        g.add((s, RDF.type, FT.Group if a.get("group") else FT.Person))
        g.add((s, RDFS.label, Literal(a["label"])))
        for m in a.get("members", []):
            g.add((s, FT.hasMember, D["agent/" + m]))
        link(s, a.get("wikidata"))
        info = wdinfo.get(a.get("wikidata", ""), {})
        if not a.get("group"):
            if info.get("birth") is not None:
                g.add((s, FT.birthYear, Literal(info["birth"], datatype=XSD.integer)))
            if info.get("death") is not None:
                g.add((s, FT.deathYear, Literal(info["death"], datatype=XSD.integer)))

    # ---- collections, kinds, figures ----
    for c in data["collections"]:
        s = D["collection/" + c["id"]]
        g.add((s, RDF.type, FT.Collection))
        g.add((s, RDFS.label, Literal(c["label"])))
        link(s, c.get("wikidata"))
    for k in data["kinds"]:
        s = D["kind/" + k["id"]]
        g.add((s, RDF.type, FT.CharacterKind))
        g.add((s, SKOS.prefLabel, Literal(k["label"], lang="en")))
        g.add((s, RDFS.label, Literal(k["label"], lang="en")))
        if "exactMatch" in k:
            g.add((s, SKOS.exactMatch, WD[k["exactMatch"]]))
        if "closeMatch" in k:
            g.add((s, SKOS.closeMatch, WD[k["closeMatch"]]))
    for f in data["figures"]:
        s = D["figure/" + f["id"]]
        g.add((s, RDF.type, FT.FolkFigure))
        g.add((s, RDFS.label, Literal(f["label"])))
        link(s, f.get("wikidata"))
        if "closeMatch" in f:
            g.add((s, SKOS.closeMatch, WD[f["closeMatch"]]))

    # ---- tales ----
    for t in data["tales"]:
        tid = t["id"]
        s = D["tale/" + tid]
        g.add((s, RDF.type, FT.Tale))
        g.add((s, RDFS.label, Literal(t["english"], lang="en")))
        g.add((s, FT.originalTitle, Literal(t["title"])))
        g.add((s, FT.fromCountry, FT[t["country"]]))
        g.add((s, FT.summary, Literal(t["summary"], lang="en")))
        if "note" in t:
            g.add((s, FT.note, Literal(t["note"], lang="en")))
        for ty in t.get("versionOf", []):
            g.add((s, FT.isVersionOf, D["type/" + ty]))
        for ty in t.get("relatedTo", []):
            g.add((s, FT.isRelatedTo, D["type/" + ty]))
        link(s, t.get("wikidata"), exact=not t.get("wikidata_general"))

        for i, r in enumerate(t.get("records", []), 1):
            rs = D[f"record/{tid}_{i}"]
            g.add((s, FT.hasRecord, rs))
            g.add((rs, RDF.type, FT.Record))
            g.add((rs, RDFS.label, Literal(f'Record {i} of {t["english"]}', lang="en")))
            if "collector" in r:
                g.add((rs, FT.collectedBy, D["agent/" + r["collector"]]))
            if "collection" in r:
                g.add((rs, FT.inCollection, D["collection/" + r["collection"]]))
            if "position" in r:
                g.add((rs, FT.positionInCollection, Literal(r["position"])))
            if "place" in r:
                g.add((rs, FT.recordedIn, place_uri(r["place"])))
            if "start" in r or "end" in r:
                ti = D[f"time/{tid}_{i}"]
                g.add((rs, FT.hasTime, ti))
                g.add((ti, RDF.type, FT.TimeInterval))
                if "start" in r:
                    g.add((ti, FT.startYear, Literal(r["start"], datatype=XSD.integer)))
                if "end" in r:
                    g.add((ti, FT.endYear, Literal(r["end"], datatype=XSD.integer)))
                if "date" in r:
                    g.add((ti, FT.dateLabel, Literal(r["date"])))

        local = {}  # local id -> URI, for characters, objects, places of this tale
        for c in t.get("characters", []):
            cs = D[f"character/{tid}_{c['id']}"]
            local[c["id"]] = cs
            g.add((s, FT.hasCharacter, cs))
            g.add((cs, RDF.type, FT[c["class"]]))
            g.add((cs, RDFS.label, Literal(c["name"])))
            g.add((cs, FT.hasKind, D["kind/" + c["kind"]]))
            for role in c.get("roles", []):
                g.add((cs, FT.playsRole, FT[role]))
            if "portrays" in c:
                g.add((cs, FT.portrays, D["figure/" + c["portrays"]]))
        for o in t.get("objects", []):
            os_ = D[f"object/{tid}_{o['id']}"]
            local[o["id"]] = os_
            g.add((s, FT.hasObject, os_))
            g.add((os_, RDF.type, FT.MagicObject if o.get("magic") else FT.StoryObject))
            g.add((os_, RDFS.label, Literal(o["label"], lang="en")))
        for p in t.get("places", []):
            ps = D[f"storyplace/{tid}_{p['id']}"]
            local[p["id"]] = ps
            g.add((ps, RDF.type, FT.StoryPlace))
            g.add((ps, RDFS.label, Literal(p["label"], lang="en")))
        for e in t.get("events", []):
            es = D[f"event/{tid}_{e['id']}"]
            g.add((s, FT.hasEnding if e.get("ending") else FT.hasEvent, es))
            g.add((es, RDF.type, FT.PlotEvent))
            g.add((es, FT.eventType, FT[e["type"]]))
            g.add((es, RDFS.label, Literal(f'{t["english"]}: {e["type"]}', lang="en")))
            for a in e.get("agent", []):
                g.add((es, FT.hasAgent, local[a]))
            for a in e.get("patient", []):
                g.add((es, FT.hasPatient, local[a]))
            for o in e.get("object", []):
                g.add((es, FT.usesObject, local[o]))
            if "place" in e:
                g.add((es, FT.takesPlaceIn, local[e["place"]]))
            if "result" in e:
                g.add((es, FT.result, Literal(e["result"], lang="en")))

    # ---- OWL has no "unique name assumption": say that all tales are different ----
    from rdflib.collection import Collection
    alldiff, members = BNode(), BNode()
    g.add((alldiff, RDF.type, OWL.AllDifferent))
    g.add((alldiff, OWL.distinctMembers, members))
    Collection(g, members, [D["tale/" + t["id"]] for t in data["tales"]])

    # ---- what Wikidata says about ATU codes (for comparison, CQ11) ----
    for qid, info in wdinfo.items():
        for code in info.get("atu", []):
            g.add((WD[qid], URIRef("http://www.wikidata.org/prop/direct/P2540"), Literal(code)))
    return g


if __name__ == "__main__":
    graph = build()
    out = ROOT / "data/kg.ttl"
    header = ("# Knowledge graph: our folktale data (Step 6)\n"
              "# GENERATED by scripts/build_kg.py from data/raw/tales.yaml – do not edit by hand.\n\n")
    out.write_text(header + graph.serialize(format="turtle"), encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}: {len(graph)} triples")
