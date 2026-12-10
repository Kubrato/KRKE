# Competency questions (Step 3)

A **competency question (CQ)** is a question our knowledge graph must be able to answer.
CQs are our **requirements**: later, every CQ becomes one SPARQL query in `queries/`, and we test the graph with it (Step 8).

This file has three parts:

1. [How to write a good CQ](#1-how-to-write-a-good-cq) (the rules)
2. [Our CQs](#2-our-cqs) (draft list, based on `tales-list.md`)
3. [Negative CQs](#3-negative-cqs-things-that-must-be-impossible) (things that must be impossible)

---

## 1. How to write a good CQ

### The rules

| # | Rule | Bad example | Good example |
|---|---|---|---|
| 1 | **Comes from a story.** Every CQ comes from one of our stories (Step 2). | "What is a fairy tale?" | "Which versions of Cinderella exist, and in which country?" (from story S1) |
| 2 | **Can be answered with our data.** The answer must be in our graph, not in someone's head. | "Why is Cinderella popular?" | "Who collected *Aschenputtel*, and in which year?" |
| 3 | **Has a clear, checkable answer.** A list of things, a number, a date, or yes/no. | "What is interesting about Japanese tales?" | "Which tale types have a Japanese version?" |
| 4 | **Is general, with a placeholder.** Write it with `X` so it works for any tale. Then give one real example. | "Who is the helper in Aschenputtel?" (only one tale) | "Who is the helper in each version of tale type **X**?" e.g. X = ATU 510A |
| 5 | **Asks one thing.** If you write "and" twice, split it. | "Who wrote it, when, where, and what objects appear?" | Two CQs: one for collector + year, one for objects. |
| 6 | **Has an expected answer.** We write the answer *before* we build the graph. Then we can test it. | (no answer written) | "Expected: Aschenputtel (DE), La gatta Cenerentola (IT), Komebuku Awabuku (JP), Kül kedisi (TR)" |
| 7 | **Uses our words, not ontology words.** Write it in normal English. The ontology terms come later. | "Retrieve all ?x where ?x isVersionOf :ATU510A" | "Which versions of tale type X exist?" |

### The template for each CQ

Every CQ in part 2 has these fields:

- **ID** – `CQ01`, `CQ02` … (the SPARQL file will have the same name: `queries/cq01.rq`)
- **Question** – the general question, with `X` if needed
- **Example** – the question with a real value for `X`
- **Expected answer** – what the graph should return (from our `tales-list.md`)
- **Story** – which story it comes from (S1–S5, see below)
- **Needs** – the classes/properties we will probably need (first idea, may change in Step 5)

### Our stories (suggestion for `stories.md`)

CQs must come from stories. These are the 5 stories the CQs below come from. We can copy them into `stories.md` and improve them.

- **S1 – One type, many versions.** *"Aschenputtel (Brothers Grimm, 1812), La gatta Cenerentola (Basile, 1634), Komebuku Awabuku (Japanese oral tradition) and Kül kedisi (Turkish, TTV 60) are all versions of the Cinderella type, ATU 510A."*
- **S2 – Sources and time.** *"Kül kedisi is described in the Eberhard & Boratav catalogue (1953). One version was recorded in İstanbul and printed by N. Tezel. The oldest written version of the Cupid and Psyche type is by Apuleius (2nd century AD)."*
- **S3 – Same role, different character.** *"In every Cinderella version the heroine gets magic help, but the helper is different: birds and a tree in Germany, a date tree in Italy, a white bird (her dead mother) in Japan, and a cow in Turkey."*
- **S4 – Objects and events.** *"In Issun-bōshi the one-inch boy defeats an oni and takes its magic mallet. In Aschenputtel the prince finds the heroine with a golden shoe she lost."*
- **S5 – Unique tales and gaps.** *"Momotarō exists only in Japan and Keloğlan only in Turkey. We found Rapunzel in Germany, Italy and Turkey, but not in Japan."*

---

## 2. Our CQs

### A. Tale types and versions (the main part of the project)

**CQ01**
- **Question:** Which versions of tale type X exist, and from which country is each version?
- **Example:** X = ATU 510A (Cinderella)
- **Expected answer:** Aschenputtel – Germany; La gatta Cenerentola – Italy; Komebuku Awabuku – Japan; Kül kedisi – Turkey
- **Story:** S1
- **Needs:** `Tale`, `TaleType`, `Country`, `isVersionOf`, `fromCountry`

**CQ02**
- **Question:** Which tale types have a version in all four of our countries?
- **Example:** –
- **Expected answer:** e.g. ATU 510A, ATU 480, ATU 503, ATU 700 (check again when `tales-list.md` is final)
- **Story:** S1
- **Needs:** `isVersionOf`, `fromCountry`, counting in SPARQL (`COUNT(DISTINCT ?country) = 4`)

**CQ03**
- **Question:** Which tale types have no version from country X in our graph?
- **Example:** X = Japan
- **Expected answer:** ATU 310 (Rapunzel), ATU 709 (Snow White) …
- **Story:** S5
- **Needs:** same as CQ01, plus `FILTER NOT EXISTS` in SPARQL.
- **Note:** this means "not in **our** graph", not "does not exist in the world" (open world assumption). We say this in the presentation.

**CQ04**
- **Question:** Which tales exist in only one of our countries (unique tales)?
- **Example:** –
- **Expected answer:** Momotarō (Japan), Keloğlan tales (Turkey) … (to be filled when we add unique tales)
- **Story:** S5
- **Needs:** `Tale`, `fromCountry`, maybe a class `UniqueTale` or just a query

**CQ05**
- **Question:** Which number does tale X have in each tale index (ATU, the Turkish TTV catalogue, the Japanese Ikeda index)?
- **Example:** X = Kül kedisi
- **Expected answer:** ATU 510A, TTV 60
- **Other examples:** Shita-kiri Suzume → ATU 480, Ikeda 480D; Hachikazuki → Ikeda 510C
- **Story:** S1, S2
- **Needs:** `TaleIndex` (ATU, TTV, Ikeda), `TaleType`, `hasCode`, `inIndex` — one tale can be in several index systems

**CQ06**
- **Question:** Which tales are only *related* to tale type X (similar, but scholars do not call them a real version)?
- **Example:** X = ATU 510A
- **Expected answer:** Tülüce (Turkey, TTV 189); for ATU 408: Uriko-hime (Japan)
- **Story:** S1
- **Needs:** two properties: `isVersionOf` (strong) and `isRelatedTo` (weak, the ≈ in our table)

### B. Sources, collectors and time

**CQ07**
- **Question:** Who collected or wrote tale X, in which book or collection, and in which year?
- **Example:** X = Aschenputtel
- **Expected answer:** Brothers Grimm; *Kinder- und Hausmärchen* (KHM 21); 1812
- **Story:** S2
- **Needs:** `Collector` (a person), `Collection`, `collectedBy`, `publishedIn`, `year`

**CQ08**
- **Question:** What is the oldest written version of each tale type?
- **Example:** –
- **Expected answer:** ATU 425A → Amor e Psiche (Apuleius, 2nd c. AD); ATU 503 → Kobutori Jīsan (*Uji Shūi Monogatari*, early 13th c.); ATU 408 → Le tre cetre (Basile, 1634–36)
- **Story:** S2
- **Needs:** dates. **Problem:** many dates are not exact years ("2nd century", "Muromachi period", "1634–36"). We need a time interval with a start and an end year (pattern: *Time interval*).

**CQ09**
- **Question:** Which tales were written down before year X?
- **Example:** X = 1800
- **Expected answer:** La gatta Cenerentola, Le tre cetre, Costantino Fortunato, Amor e Psiche, Kobutori Jīsan, Issun-bōshi, Hachikazuki …
- **Story:** S2
- **Needs:** same time interval as CQ08 (we compare with the **end** year)

**CQ10**
- **Question:** In which place (city, region) was version X recorded, and where is the record kept?
- **Example:** X = the Turkish Thumbling (TTV 288)
- **Expected answer:** Yazılıkaya, Afyon; archive collection *Afyon 1*, tale 14
- **Story:** S2
- **Needs:** `Place`, `recordedIn`, `partOf` (Afyon is part of Turkey), `ArchiveRecord`

**CQ11**
- **Question:** Which tales and tale types in our graph are linked to Wikidata, and which are not?
- **Example:** –
- **Expected answer:** linked: Aschenputtel, Frau Holle, Issun-bōshi …; not linked: most Turkish versions (Kül kedisi, Das Katzenhaus …)
- **Story:** S5
- **Needs:** `owl:sameAs` to Wikidata. **This shows what our project adds to the web.**

### C. Characters and roles

**CQ12**
- **Question:** In each version of tale type X, who plays the role of hero, villain and helper?
- **Example:** X = ATU 510A
- **Expected answer (helper):** birds + tree (DE), date tree (IT), white bird / dead mother (JP), cow (TR); villain: the stepmother in all four
- **Story:** S3
- **Needs:** `Character`, `Role` (Propp's roles: Hero, Villain, Helper, Donor, FalseHero …), *Role pattern*

**CQ13**
- **Question:** Which characters are animals, and which role do they play?
- **Example:** –
- **Expected answer:** sparrow (Shita-kiri Suzume, donor), fox (Der Müller und der Fuchs, helper), cat (Costantino Fortunato, helper), cow (Kül kedisi, helper), tanuki (Bunbuku Chagama) …
- **Story:** S3
- **Needs:** `Animal` as a subclass of `Character`, and the Role pattern

**CQ14**
- **Question:** For role R in tale type X, which **kind** of character plays it in each country?
- **Example:** R = helper, X = ATU 545B (Puss in Boots)
- **Expected answer:** cat (IT, DE), fox (TR), tanuki (JP)
- **Story:** S3
- **Needs:** characters have a type (cat, fox …) — maybe link to Wikidata animal classes

**CQ15**
- **Question:** Which supernatural beings appear in our tales, and in which countries?
- **Example:** –
- **Expected answer:** oni (JP), peri (TR), fairies and witches (IT, DE), "little people" (DE)
- **Story:** S3, S4
- **Needs:** `SupernaturalBeing` as a subclass of `Character`

### D. Objects, events and endings

**CQ16**
- **Question:** Which magic objects appear in the versions of tale type X?
- **Example:** X = ATU 709 (Snow White)
- **Expected answer:** magic mirror and poisoned apple (DE); in Turkey the stepmother asks the Moon instead of a mirror
- **Story:** S4
- **Needs:** `MagicObject`, `usesObject`

**CQ17**
- **Question:** Which plot events appear in versions from more than one country?
- **Example:** event = "the heroine loses a shoe"
- **Expected answer:** Aschenputtel (DE), La gatta Cenerentola (IT), Kül kedisi (TR)
- **Story:** S1, S4
- **Needs:** `PlotEvent`, `EventType`, `hasEvent`

**CQ18**
- **Question:** In event E, who does what to whom, with which object, and where?
- **Example:** E = the main fight in Issun-bōshi
- **Expected answer:** agent: Issun-bōshi; patient: the oni; object: the magic mallet; result: he grows tall
- **Story:** S4
- **Needs:** *Situation / n-ary event pattern*: `hasAgent`, `hasPatient`, `usesObject`, `takesPlaceIn`

**CQ19**
- **Question:** How does each version of tale type X end (marriage, reward, punishment …)?
- **Example:** X = ATU 480
- **Expected answer:** Frau Holle: the kind girl gets gold, the lazy girl gets pitch; Shita-kiri Suzume: the kind man gets treasure, the greedy wife gets monsters
- **Story:** S4
- **Needs:** `Ending` / `Outcome`, linked to the character who gets it

---

## 3. Negative CQs (things that must be impossible)

These are rules. The reasoner (HermiT) or a SPARQL check must find them as **errors**. In the presentation they show that our ontology is strict enough.

| ID | Must be impossible | How we check it |
|---|---|---|
| N1 | One tale version comes from two different countries. | `fromCountry` is a functional property → reasoner |
| N2 | Something is both a `Character` and a `Place`. | disjoint classes → reasoner |
| N3 | A `Tale` (a version) is also a `TaleType`. | disjoint classes → reasoner (avoids the anti-pattern "version = subclass of type") |
| N4 | A tale was collected before its collector was born. | SPARQL `ASK` query (OWL cannot compare dates) |
| N5 | A tale is a version of itself. | `isVersionOf` is irreflexive → reasoner |

---

## Checklist before we finish Step 3

- [x] Every CQ comes from a story in `stories.md`
- [x] Every CQ has an expected answer from `tales-list.md`
- [x] We have 10–20 CQs (now: 19 + CQ11b + 5 negative)
- [ ] Each country expert checked the expected answers for their country
- [x] Must-have vs nice-to-have: all 19 CQs are now answered, so we keep them all
- [x] Next step: for each CQ, write CQ → problem → pattern (Step 4) → see [patterns.md](patterns.md)

---

## 4. Status after testing (Step 8)

Every CQ is now a SPARQL file in [`queries/`](../queries) (`cq01.rq` … `cq19.rq`, `n4.rq`).
The expected answer is written in the header of each file (`# expect: …`), and
`scripts/run_queries.py` checks it automatically. **All tests pass.** Full answers: [query-results.md](query-results.md).

The negative CQs N1, N2, N3, N5 are tested with the HermiT reasoner (`scripts/check_reasoner.py`): we add the wrong fact and the reasoner must find an inconsistency. N4 is tested with SPARQL (`n4.rq`).

**What changed while testing:**

| CQ | Change |
|---|---|
| CQ02 | Confirmed: exactly 4 types are in all four countries (ATU 510A, 480, 503, 700). |
| CQ11 | Added **CQ11b** (count per country). Result: Wikidata knows the ATU type of 7/7 linked German tales, 5/7 Italian, 1/9 Japanese, 0/3 Turkish. |
| CQ13, CQ14 | *Bunbuku Chagama* (tanuki) is now only **related** to ATU 545B (see below), so CQ14 shows a "link" column (version / related). |
| CQ18 | The example became "all events of Issun-bōshi": the fight with the oni and the growing with the magic mallet are two separate events. |
| – | Three Japanese tales were moved from "version" to "**related**" (≈): *Ikkyū-san* (ATU 1640), *Tsuru no Ongaeshi* (ATU 425A), *Bunbuku Chagama* (ATU 545B). Their plots share only one idea with the type. *Urashima Tarō* was moved from ATU 410 to the unique Japanese tales. **Saya, please check these four.** |
