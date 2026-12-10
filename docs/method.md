# Method, sources and limits

## The XD steps we followed

| Step | What we did | Where |
|---|---|---|
| 1. Find the tales | 12 shared ATU types, versions from 4 countries, plus 9 unique tales | [tales-list.md](tales-list.md), [turkish-sources.md](turkish-sources.md) |
| 2. Stories | 5 stories from 5 kinds of users | [stories.md](stories.md) |
| 3. Competency questions | 19 CQs + 5 negative CQs, each with an expected answer | [competency-questions.md](competency-questions.md) |
| 4. Patterns | CQ → problem → ODP table, anti-patterns avoided | [patterns.md](patterns.md) |
| 5. Ontology | 26 classes, 27 object properties, 11 data properties, aligned to DUL, schema.org, FOAF, SKOS | [ontology/folktales.ttl](../ontology/folktales.ttl), [diagram](diagrams/ontology.md) |
| 6. Data | Curated YAML → RDF with Python + rdflib | [data/raw/tales.yaml](../data/raw/tales.yaml) → [data/kg.ttl](../data/kg.ttl) |
| 7. Linking | `owl:sameAs` to Wikidata and DBpedia; facts imported from Wikidata | [scripts/fetch_wikidata.py](../scripts/fetch_wikidata.py) |
| 8. Testing | CQ verification (SPARQL), inference tests and error provocation (HermiT) | [query-results.md](query-results.md) |
| 9. Documentation | This folder + the website pages | `docs/` |

## Knowledge extraction: where the data comes from

| Source | What we took | How |
|---|---|---|
| Eberhard & Boratav, *Typen türkischer Volksmärchen* (1953), scanned book | Turkish types (TTV), number of variants, places, archive references, the Aarne → TTV table | **Manual extraction** from the scanned pages (the scan has no text layer, so OCR/NLP tools could not read it). Notes in [turkish-sources.md](turkish-sources.md) |
| Grimm KHM, Basile, Straparola, Crane, Kúnos, Japanese collections | Titles, collectors, dates, summaries | Wikipedia, Ashliman's *Folktexts*, the Yanagita guide |
| Wikidata (SPARQL endpoint) | Labels, ATU codes (P2540), birth/death years (P569/P570), English Wikipedia page | **Automatic**: `scripts/fetch_wikidata.py`, saved in `data/raw/wikidata.json` |
| DBpedia | Resource URIs | Built from the English Wikipedia title that Wikidata gives |
| Tale summaries | Characters, roles, objects, events | **Manual annotation** following our patterns (one block per tale in `tales.yaml`) |

**About FRED / entity linking.** The plan in the README was to run FRED and DBpedia Spotlight on the summaries. On 2026-12-10 the public DBpedia Spotlight API did not answer, and FRED needs a personal API key. So the characters and events are annotated by hand. If we want to show FRED in the presentation, we can run 2–3 summaries through the FRED web demo and compare its output with our hand annotation (good material for a "manual vs. automatic" slide).

**Checking Wikidata IDs.** Every Q-id we wrote was checked by the fetch script. This found 2 wrong IDs (one for the ATU index, one for Italo Calvino) that we then removed.

## How we tested (XD testing)

| Kind of test | What it checks | Result |
|---|---|---|
| **CQ verification** | Each CQ as SPARQL; the answer must contain the expected answer | 21/21 queries pass |
| **Inference test** | The reasoner must infer: Yazılıkaya is part of Turkey (transitive), the cow appears in Kül kedisi (inverse), ATU 510A corresponds to TTV 60 (symmetric) | 3/3 pass |
| **Consistency** | Ontology + all data together, HermiT reasoner | consistent |
| **Error provocation** | Add one wrong fact; the reasoner (or SPARQL for N4) must find it: N1 two countries, N2 character = place, N3 tale = type, N5 tale version of itself, a character in two tales, an animal that is a supernatural being, N4 record older than its collector | 7/7 found |

Problems the tests found and we fixed:
- Text with a language tag (`"…"@en`) is not `xsd:string` in OWL 2, so the reasoner said the graph was inconsistent → range changed to `rdf:langString`.
- OWL has no unique name assumption: "a character in two tales" was not detected, because the reasoner thought the two tales could be the same thing → we added `owl:AllDifferent` for all tales.

## Limits (be honest in the presentation)

- **Small sample.** 59 tales, chosen by us. It is not a full catalogue of any country.
- **Uneven sources.** The Turkish part comes mostly from one 1953 catalogue; the German part from one collection (Grimm). Italian and Japanese sources are more mixed.
- **Our own judgement.** "Version" vs "related" (≈) is partly our decision (e.g. TTV 59 = ATU 480 is our match; 4 Japanese tales were moved to ≈). We mark this with `ft:note`.
- **Manual annotation.** Characters, roles and events were annotated by hand by one team; we did not measure agreement between annotators.
- **Missing dates and titles.** Some Turkish original titles and some years are still unknown (empty in the graph).
- **Open world.** CQ03 ("no Japanese version") means "not found by us", not "does not exist".
- **Propp's roles are simplified.** We use 7 roles; one character can have more than one.

## Run it yourself

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt     # rdflib, owlready2, pyyaml, markdown
.venv/bin/python scripts/fetch_wikidata.py     # optional: refresh data/raw/wikidata.json (needs internet)
.venv/bin/python scripts/build_kg.py           # data/raw/tales.yaml -> data/kg.ttl
.venv/bin/python scripts/check_reasoner.py     # HermiT tests (needs Java)
.venv/bin/python scripts/run_queries.py        # SPARQL tests -> docs/query-results.md
.venv/bin/python scripts/build_site.py         # website pages in docs/
```

To use GraphDB or Fuseki instead: load `ontology/folktales.ttl` and `data/kg.ttl` into one repository and paste any file from `queries/`.

## References

- Gangemi, A. & Presutti, V. (2009). Ontology Design Patterns. *Handbook on Ontologies*.
- Presutti, V. et al. (2012). eXtreme Design with content ontology design patterns.
- Propp, V. (1928/1968). *Morphology of the Folktale*.
- Uther, H.-J. (2004). *The Types of International Folktales* (ATU).
- Eberhard, W. & Boratav, P. N. (1953). *Typen türkischer Volksmärchen*. Wiesbaden: Steiner.
- Ikeda, H. (1971). *A Type and Motif Index of Japanese Folk-Literature*.
- Ashliman, D. L. *Folktexts*. https://sites.pitt.edu/~dash/folktexts.html
