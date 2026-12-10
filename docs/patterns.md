# Patterns (Step 4): CQ → problem → pattern

In XD we do not invent the model from zero. For each CQ we name the modelling **problem**, then pick an existing **Ontology Design Pattern** (ODP) from [ontologydesignpatterns.org](http://www.ontologydesignpatterns.org) or from DOLCE-UltraLite (DUL).
Our classes and properties are aligned to DUL with `rdfs:subClassOf` / `rdfs:subPropertyOf` (see [ontology/folktales.ttl](../ontology/folktales.ttl)).

| CQs | Problem | Pattern we reused | How it looks in our ontology |
|---|---|---|---|
| CQ01, CQ02, CQ03 | One abstract tale type has many national versions | **Description & Situation** (DUL) – the type is a *description*, each version *expresses* it | `ft:TaleType ⊑ dul:Description`, `ft:Tale ⊑ dul:InformationObject`, `ft:isVersionOf ⊑ dul:expresses` |
| CQ05 | One tale has a number in several indexes (ATU, TTV, Ikeda); the indexes match each other | **Collection** (members of an index) + a symmetric **alignment** link | `ft:TaleType ft:inIndex ft:TaleIndex`, `ft:correspondsTo` (symmetric) |
| CQ06 | "Is a version" vs "is only similar" | Two properties with different strength (inspired by SKOS exact/close match) | `ft:isVersionOf` (strong) and `ft:isRelatedTo` (weak) |
| CQ07, CQ10 | A tale (the story) vs. the book / manuscript where it is written | **Information Realization** (DUL) | `ft:Record ⊑ dul:InformationRealization`, `ft:isRecordOf ⊑ dul:realizes`, `ft:inCollection`, `ft:collectedBy` |
| CQ08, CQ09 | Dates are fuzzy ("2nd century", "Muromachi period", "1634–36") | **Time Interval** | `ft:TimeInterval` with `ft:startYear`, `ft:endYear`, `ft:dateLabel` |
| CQ10 | Village → district → province → country | **Part-of** (transitive) | `ft:isPartOf` is transitive, `⊑ dul:isPartOf` |
| CQ12, CQ13, CQ14 | The same kind of being is the helper in one tale and the villain in another | **Agent Role** (DUL `Role` classifies an agent) + Propp's roles as individuals | `ft:playsRole ⊑ dul:classifies`; roles `ft:Hero`, `ft:Villain`, `ft:Helper`, `ft:Donor`, `ft:Princess`, `ft:FalseHero`, `ft:Dispatcher` |
| CQ14 | Compare the *kind* of character (cat vs fox), not the individual | **Classification** with SKOS concepts | `ft:hasKind` → `ft:CharacterKind ⊑ skos:Concept`, linked with `skos:exactMatch` to Wikidata (cat = Q146) |
| CQ13, CQ15 | Animals, plants, magic beings, personified things | Simple **taxonomy** with disjoint classes | `ft:Animal`, `ft:Plant`, `ft:SupernaturalBeing`, `ft:PersonifiedThing`, `ft:Human` (all disjoint) |
| CQ17, CQ18, CQ19 | "Who does what to whom, with what, where, and with which result" | **Situation / n-ary relation** (event as an individual) + **Event type** classification | `ft:PlotEvent ⊑ dul:Event` with `ft:hasAgent`, `ft:hasPatient`, `ft:usesObject`, `ft:takesPlaceIn`, `ft:result`, `ft:eventType` |
| CQ04 | Famous figures who appear in many tales (Keloğlan) | Character vs. **figure** (like role vs. player) | `ft:Character ft:portrays ft:FolkFigure` |
| CQ11 | Link our data to the Web of Data | **Linked Data alignment** | `owl:sameAs` (exact Wikidata / DBpedia item), `rdfs:seeAlso` (general item about the whole story family) |

## Anti-patterns we avoided

| Anti-pattern | Why it is wrong | What we did |
|---|---|---|
| A tale version as a **subclass** of its type (`Aschenputtel ⊑ Cinderella`) | A version is one thing, not a set of things | Versions are individuals linked with `ft:isVersionOf`; `ft:Tale` and `ft:TaleType` are disjoint (tested, N3) |
| A collection as a **class** (`GrimmTale ⊑ Tale`) | A book is a thing with members, not a type | `ft:Collection` individuals, `ft:inCollection` |
| One `year` number for every date | Loses the fuzzy dates, wrong sorting | `ft:TimeInterval` with start and end |
| `owl:sameAs` to a general Wikidata item | Would say *Aschenputtel* = the whole Cinderella family, so Kül kedisi = Aschenputtel | `rdfs:seeAlso` for general items |

## Design choices (simple notes)

- **Characters belong to one tale.** "The stepmother in Aschenputtel" and "the stepmother in Kül kedisi" are different individuals. We compare them through their kind (`stepmother`) and their role (`villain`). `ft:appearsIn` is functional (tested).
- **A tale has one country** (`ft:fromCountry` is functional, tested N1). If the same story is told in two countries, these are two versions.
- **"Not in our graph" ≠ "does not exist"** (open world). CQ03 shows what *we* have not found, not what is missing in the world.
- **Roles are individuals**, not classes, so the same character can have two roles (the slave in *Le tre cetre* is villain and false hero).
