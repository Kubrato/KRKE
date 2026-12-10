"""Step 6/7: get facts from Wikidata for every Q-id in data/raw/tales.yaml.

For each item we ask Wikidata (SPARQL endpoint) for:
  - its English label
  - its ATU code (property P2540), if any
  - birth / death year (P569 / P570), for people
  - its English Wikipedia page title (used to build the DBpedia URI)
The answer is saved in data/raw/wikidata.json, so the graph can be rebuilt offline.

Run:  .venv/bin/python scripts/fetch_wikidata.py
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ENDPOINT = "https://query.wikidata.org/sparql"
HEADERS = {"User-Agent": "KRKE-student-project/1.0 (university course project)",
           "Accept": "application/sparql-results+json"}

QUERY = """
SELECT ?item ?label ?atu ?birth ?death ?enwiki WHERE {
  VALUES ?item { %s }
  OPTIONAL { ?item rdfs:label ?label FILTER(LANG(?label) = "en") }
  OPTIONAL { ?item wdt:P2540 ?atu }
  OPTIONAL { ?item wdt:P569 ?birth }
  OPTIONAL { ?item wdt:P570 ?death }
  OPTIONAL { ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?enwiki }
}"""


def collect_qids(data):
    qids = set()
    for section in data.values():
        for entry in section:
            for key in ("wikidata", "exactMatch", "closeMatch"):
                if isinstance(entry, dict) and entry.get(key):
                    qids.add(entry[key])
    return sorted(qids)


def ask(qids):
    q = QUERY % " ".join("wd:" + x for x in qids)
    url = ENDPOINT + "?" + urllib.parse.urlencode({"query": q, "format": "json"})
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            return json.load(urllib.request.urlopen(req, timeout=60))["results"]["bindings"]
        except Exception as exc:  # rate limit or network problem: wait and retry
            print("  retry after error:", exc)
            time.sleep(65)
    raise RuntimeError("Wikidata did not answer")


def year(value):
    # "1785-01-04T00:00:00Z" -> 1785 ; "-0123-..." -> -123
    sign = -1 if value.startswith("-") else 1
    return sign * int(value.lstrip("-").split("-")[0])


def main():
    data = yaml.safe_load((ROOT / "data/raw/tales.yaml").read_text(encoding="utf-8"))
    qids = collect_qids(data)
    print(f"Asking Wikidata about {len(qids)} items ...")
    out = {}
    for i in range(0, len(qids), 100):
        for b in ask(qids[i:i + 100]):
            qid = b["item"]["value"].rsplit("/", 1)[1]
            info = out.setdefault(qid, {"label": None, "atu": [], "birth": None, "death": None, "enwiki": None})
            if "label" in b:
                info["label"] = b["label"]["value"]
            if "atu" in b and b["atu"]["value"] not in info["atu"]:
                info["atu"].append(b["atu"]["value"])
            if "birth" in b and b["birth"]["value"][:1] in "-0123456789":
                y = year(b["birth"]["value"])
                info["birth"] = y if info["birth"] is None else min(info["birth"], y)
            if "death" in b and b["death"]["value"][:1] in "-0123456789":
                info["death"] = year(b["death"]["value"])
            if "enwiki" in b:
                info["enwiki"] = b["enwiki"]["value"]
        time.sleep(2)
    missing = [q for q in qids if q not in out]
    path = ROOT / "data/raw/wikidata.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(f"Saved {len(out)} items to {path.relative_to(ROOT)}; not found: {missing or 'none'}")


if __name__ == "__main__":
    main()
