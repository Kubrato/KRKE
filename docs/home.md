# One Story, Four Cultures

**A knowledge graph of folktales from Germany, Italy, Japan and Turkey.**

The same story often lives in many countries. Cinderella is *Aschenputtel* in Germany, *La gatta Cenerentola* in Italy, *Komebuku Awabuku* in Japan and *Kül kedisi* in Turkey. Folklorists give each story family a number in the **ATU index** (Cinderella = ATU 510A). Our team is German, Italian, Japanese and Turkish, so we built a knowledge graph that links the versions from our four countries and shows what is the same and what is different: the hero, the villain, the helper, the magic objects, the events and the ending.

**Research question:** *When the same tale type travels to four cultures, what stays the same and what changes?*

{{STATS}}

## What we found

**1. Four story types are in all four countries.** Cinderella (ATU 510A), the Kind and Unkind Girls (480), the Gifts of the Little People (503) and Thumbling (700). They are "magic and reward" tales. The long European palace tales (Rapunzel, Snow White, Sleeping Beauty) have no Japanese version in our graph. *(CQ02, CQ03)*

**2. The roles stay, the characters change.** In every Cinderella the villain is the stepmother, but the magic helper is local:

| Germany | Italy | Japan | Turkey |
|---|---|---|---|
| white birds + hazel tree on the grave | a magic date tree | a white bird (the dead mother) | a cow (and a rooster) |

The same happens in Puss in Boots: the helper is a **cat** in Germany and Italy, a **fox** in Turkey, and in the related Japanese tale a **tanuki**. *(CQ12, CQ14)*

**3. Same plot, different magic.** The Turkish Snow White (*Nar tanesi*) asks **the Moon** who is the most beautiful, not a mirror, and uses **poisoned cherries**, not an apple. *(CQ16)*

**4. Some events travel everywhere.** "A greedy imitator copies the hero and fails", "a kindness test", "magic help", "reward" and "punishment" appear in all four countries; "losing a shoe" only in Germany, Italy and Turkey. *(CQ17)*

**5. Italy and Japan wrote their tales down first.** All 15 tales written down before 1800 are Italian (Apuleius, Straparola, Basile) or Japanese (*Uji Shūi Monogatari*, *Otogi-zōshi*). The German and Turkish versions come from 19th–20th century collectors. *(CQ08, CQ09)*

**6. The Web knows German tales much better than Japanese or Turkish ones.**

| | tales in our graph | on Wikidata (exact item) | Wikidata knows the ATU type |
|---|---|---|---|
| Germany | 13 | 7 | 7 |
| Italy | 19 | 7 | 5 |
| Japan | 12 | 9 | **1** |
| Turkey | 15 | 3 | **0** |

Our graph adds the missing type information, e.g. *Kobutori Jīsan* = ATU 503, *Issun-bōshi* = ATU 700, and 10 Turkish versions with their TTV and ATU numbers from the Eberhard & Boratav catalogue (1953). *(CQ11)*

## How it was built

We used the **eXtreme Design (XD)** method: stories → competency questions → ontology design patterns → ontology → data → SPARQL tests. Every competency question is a SPARQL query with an expected answer, and the reasoner (HermiT) tests the rules: all 21 queries, 3 inference tests and 7 error-provocation tests pass. See [Method](method.html), [Ontology](ontology.html) and [Queries](queries.html).
