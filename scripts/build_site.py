"""Step 9: build the project website in docs/ (for GitHub Pages: Settings → Pages →
"Deploy from a branch" → main, folder /docs).

Pages: index.html (home + findings), ontology.html (diagram + term tables made
from ontology/folktales.ttl), queries.html (from docs/query-results.md),
method.html (stories, CQs, patterns, method and limits).

Run after run_queries.py:  .venv/bin/python scripts/build_site.py
"""
import html
import re
from pathlib import Path

import markdown
from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
FT = Namespace("https://github.com/Kubrato/KRKE/ontology/folktales#")
REPO = "https://github.com/Kubrato/KRKE/blob/main/"

PAGES = [("index.html", "Home"), ("ontology.html", "Ontology"),
         ("queries.html", "Queries"), ("method.html", "Method")]

CSS = """
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;max-width:1100px;margin:0 auto;padding:0 20px 60px;color:#1d1d1f;line-height:1.55}
nav{display:flex;gap:18px;padding:18px 0;border-bottom:1px solid #ddd;margin-bottom:24px;align-items:baseline}
nav b{margin-right:auto;font-size:1.1em} nav a{color:#555;text-decoration:none} nav a.on{color:#000;font-weight:600}
h1{font-size:1.9em;margin-top:.4em} h2{margin-top:1.8em;border-bottom:1px solid #eee;padding-bottom:4px}
table{border-collapse:collapse;margin:12px 0;font-size:.92em;display:block;overflow-x:auto}
th,td{border:1px solid #ddd;padding:5px 9px;text-align:left;vertical-align:top} th{background:#f5f5f7}
pre{background:#f6f8fa;padding:12px;overflow-x:auto;font-size:.85em;border-radius:6px} code{font-size:.9em}
.stats{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0}
.stat{border:1px solid #ddd;border-radius:8px;padding:10px 16px;min-width:110px}
.stat b{display:block;font-size:1.6em}
footer{margin-top:50px;color:#777;font-size:.85em}
"""


def page(name, title, body):
    nav = "".join(f'<a href="{f}"{" class=on" if f == name else ""}>{t}</a>' for f, t in PAGES)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} – One Story, Four Cultures</title><style>{CSS}</style></head>
<body><nav><b>One Story, Four Cultures</b>{nav}</nav>
{body}
<footer>KRKE group project – Kübra, Johanna, Saya, Andrea · Knowledge Representation &amp; Extraction ·
<a href="https://github.com/Kubrato/KRKE">source on GitHub</a></footer>
<script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
document.querySelectorAll("pre code.language-mermaid").forEach(c => {{
  const d = document.createElement("div"); d.className = "mermaid"; d.textContent = c.textContent;
  c.parentElement.replaceWith(d); }});
mermaid.initialize({{startOnLoad:false}}); await mermaid.run();
</script></body></html>"""


def md(text):
    # links between our markdown files become links to pages or to GitHub
    text = re.sub(r"\]\((?!http)([^)#]+\.md)(#[^)]*)?\)", lambda m: f"]({REPO}docs/{m.group(1)}{m.group(2) or ''})", text)
    text = re.sub(r"\]\(\.\./([^)]+)\)", lambda m: f"]({REPO}{m.group(1)})", text)
    return markdown.markdown(text, extensions=["tables", "fenced_code", "toc"])


def stats(g):
    def count(cls):
        q = f"SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE {{ ?x a/rdfs:subClassOf* <{cls}> }}"
        return int(next(iter(g.query(q, initNs={"rdfs": RDFS})))[0])
    return [("tales", count(FT.Tale)), ("tale types", count(FT.TaleType)),
            ("characters", count(FT.Character)), ("plot events", count(FT.PlotEvent)),
            ("records", count(FT.Record)), ("links to Wikidata/DBpedia", len(set(g.triples((None, OWL.sameAs, None))))),
            ("triples", len(g))]


def term_tables(onto):
    def label(x):
        return onto.value(x, RDFS.label) or x.split("#")[-1]

    def rows(kind):
        out = []
        for s in sorted(set(onto.subjects(RDF.type, kind)), key=str):
            if not str(s).startswith(str(FT)):
                continue
            extra = ""
            if kind == OWL.Class:
                sup = [str(o).split("#")[-1].split("/")[-1] for o in onto.objects(s, RDFS.subClassOf)]
                extra = ", ".join(sup)
            else:
                d, r = onto.value(s, RDFS.domain), onto.value(s, RDFS.range)
                chars = [str(t).split("#")[-1].replace("Property", "") for t in onto.objects(s, RDF.type)
                         if t not in (OWL.ObjectProperty, OWL.DatatypeProperty)]
                extra = f"{(d or '').split('#')[-1]} → {(r or '').split('#')[-1]}" + (f" ({', '.join(chars)})" if chars else "")
            out.append(f"<tr><td><code>ft:{s.split('#')[-1]}</code></td><td>{html.escape(extra)}</td>"
                       f"<td>{html.escape(str(onto.value(s, RDFS.comment) or label(s)))}</td></tr>")
        return "\n".join(out)

    h = ""
    for title, kind, col in [("Classes", OWL.Class, "subclass of"),
                             ("Object properties", OWL.ObjectProperty, "domain → range"),
                             ("Data properties", OWL.DatatypeProperty, "domain → range")]:
        h += f"<h2>{title}</h2><table><tr><th>term</th><th>{col}</th><th>meaning</th></tr>{rows(kind)}</table>"
    return h


def main():
    onto = Graph().parse(ROOT / "ontology/folktales.ttl")
    g = Graph().parse(ROOT / "ontology/folktales.ttl")
    g.parse(ROOT / "data/kg.ttl")

    # ---- Home ----
    tiles = "".join(f'<div class="stat"><b>{n}</b>{t}</div>' for t, n in stats(g))
    home = (DOCS / "home.md").read_text(encoding="utf-8").replace("{{STATS}}", f'<div class="stats">{tiles}</div>')
    (DOCS / "index.html").write_text(page("index.html", "Home", md(home)), encoding="utf-8")

    # ---- Ontology ----
    diagram = (DOCS / "diagrams/ontology.md").read_text(encoding="utf-8")
    example = re.search(r"(?s)<https://github.com/Kubrato/KRKE/data/tale/KulKedisi> .*?\.\n\n", (ROOT / "data/kg.ttl").read_text(encoding="utf-8"))
    body = ("<h1>Ontology</h1><p>Namespace <code>https://github.com/Kubrato/KRKE/ontology/folktales#</code> (prefix <code>ft:</code>). "
            f'Download: <a href="{REPO}ontology/folktales.ttl">folktales.ttl</a> · <a href="{REPO}data/kg.ttl">kg.ttl</a>. '
            f'Patterns: <a href="method.html#patterns-step-4-cq-problem-pattern">see Method</a>.</p>'
            + md(diagram.split("\n", 1)[1])
            + "<h2>One tale in Turtle</h2><pre><code>" + html.escape(example.group(0) if example else "") + "</code></pre>"
            + term_tables(onto))
    (DOCS / "ontology.html").write_text(page("ontology.html", "Ontology", body), encoding="utf-8")

    # ---- Queries ----
    q = (DOCS / "query-results.md").read_text(encoding="utf-8").replace("GENERATED by `scripts/run_queries.py` – do not edit by hand.",
         "Every competency question is one SPARQL file in <code>queries/</code>. The expected answer is in the file header and is checked automatically.")
    (DOCS / "queries.html").write_text(page("queries.html", "Queries", md(q)), encoding="utf-8")

    # ---- Method ----
    parts = [(DOCS / f).read_text(encoding="utf-8") for f in ("method.md", "stories.md", "competency-questions.md", "patterns.md")]
    (DOCS / "method.html").write_text(page("method.html", "Method", md("\n\n---\n\n".join(parts))), encoding="utf-8")
    print("Wrote docs/index.html, ontology.html, queries.html, method.html")


if __name__ == "__main__":
    main()
