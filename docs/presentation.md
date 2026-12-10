# Presentation plan (Step 10)

About 15 minutes, 4 speakers. Each person presents their country's examples where possible.
Numbers below come from [query-results.md](query-results.md) – run the scripts again before the exam if the data changes.

| # | Slide | Content | Who (suggestion) |
|---|---|---|---|
| 1 | **One story, four cultures** | Cinderella in 4 countries: Aschenputtel, La gatta Cenerentola, Komebuku Awabuku, Kül kedisi. The research question. | everyone |
| 2 | **Method: XD** | stories → CQs → patterns → ontology → data → tests. 5 stories, 19 CQs + 5 negative CQs. | |
| 3 | **Stories and CQs** | Show S3 ("same role, different character") → CQ12 → its SPARQL → the answer table. | |
| 4 | **Patterns** | Description & Situation (type ↔ version), Information Realization (tale ↔ record), Agent Role (Propp), n-ary event, Time Interval, Part-of. One line each, from [patterns.md](patterns.md). | |
| 5 | **The ontology** | The class diagram ([diagrams/ontology.md](diagrams/ontology.md)) + the Kül kedisi example graph. Anti-patterns we avoided (version ≠ subclass). | |
| 6 | **Knowledge extraction** | Sources: scanned Turkish catalogue (manual), Wikidata SPARQL (automatic), summaries (manual annotation). Why FRED/Spotlight were not used for the final data. 2 wrong Wikidata IDs found by our script. | |
| 7 | **Linking** | 128 `owl:sameAs` links to Wikidata/DBpedia. `sameAs` vs `seeAlso` (general items). | |
| 8 | **Result 1 – shared and local** | CQ02: 4 types in all 4 countries. CQ12 table (helpers: birds/tree, date tree, white bird, cow). CQ14 (cat, cat, fox, tanuki). CQ16 (mirror vs Moon). | |
| 9 | **Result 2 – the Web gap** | CQ11b table: Wikidata knows the ATU type for 7/7 German, 5/7 Italian, 1/9 Japanese, 0/3 Turkish linked tales. Our graph fills this gap. | |
| 10 | **Testing** | 21/21 SPARQL tests, 3 inference tests, 7 error-provocation tests. Two bugs the tests found (language-tagged strings, no unique name assumption). | |
| 11 | **Limits and future work** | Small sample, one main Turkish source, our own "version vs related" decisions, manual annotation. Future: add the ATU codes to Wikidata, run FRED, more unique tales, annotator agreement. | |

**Live demo idea (1 minute):** open GraphDB (or the website's Queries page), run `cq01.rq` with ATU 510A, then change it to ATU 503 and run again.
