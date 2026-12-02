#!/usr/bin/env python3
"""Consistency checks for the atlas data. Standard library only: python3 -I scripts/check.py"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def load(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


cats = {c["id"] for c in load("categories")}
kinds = {k["id"] for k in load("kinds")}
nodes = load("nodes")
edges = load("edges")
sources = load("sources")
node_ids = {n["id"] for n in nodes}
edge_ids = {e["id"] for e in edges}
keys = {s["key"] for s in sources}
used = set()


def check(ok, message):
    if not ok:
        errors.append(message)


def check_sources(where, items):
    check(items, f"{where}: no source")
    for s in items:
        check(s.get("key") in keys, f"{where}: source key {s.get('key')!r} does not resolve")
        check(s.get("place"), f"{where}: source without place")
        used.add(s.get("key"))


check(kinds >= {"EQ", "EQ-dom", "MAP", "DIV"}, f"a base edge kind is missing: {sorted(kinds)}")
check(len(node_ids) == len(nodes), "duplicate node id")
check(len(edge_ids) == len(edges), "duplicate edge id")
check(len(keys) == len(sources), "duplicate source key")
for n in nodes:
    check(n.get("category") in cats, f"{n['id']}: unknown category")
    check(n.get("name") and n.get("short") and n.get("postulates"), f"{n['id']}: missing field")
    check_sources(n["id"], n.get("quotes"))
    for v in n.get("varies", []):
        for e in v["edges"]:
            check(e in edge_ids, f"{n['id']}: varies refers to unknown edge {e}")
for e in edges:
    check(e.get("from") in node_ids and e.get("to") in node_ids, f"{e['id']}: endpoint does not exist")
    check(e.get("kind") in kinds, f"{e['id']}: invalid kind {e.get('kind')!r}")
    check(e.get("class") and e.get("statement"), f"{e['id']}: missing class or statement")
    check(e.get("kind") != "DIV" or e.get("status"), f"{e['id']}: DIV without experimental status")
    check_sources(e["id"], e.get("sources"))
    for m in re.finditer(r"\(([A-Z][A-Z0-9]*) (?:p|§|slide|ch\.)", e["statement"] + e.get("status", "")):
        check(m[1] in keys, f"{e['id']}: cited key {m[1]} does not resolve")
for k in sorted(keys - used):
    check(False, f"source {k} is not used")
for s in sources:
    check(s.get("authors") and s.get("title"), f"source {s['key']}: missing field")
    if s.get("arxiv"):
        check(re.fullmatch(r"(\d{4}\.\d{4,5}|[a-z-]+/\d{7})v\d+", s["arxiv"]), f"source {s['key']}: bad arXiv id")
    if s.get("doi"):
        check(re.fullmatch(r"10\.\d{4,9}/\S+", s["doi"]), f"source {s['key']}: bad DOI")
    check("url" not in s, f"source {s['key']}: only arXiv ids and DOIs are linked")

# Banned strings: kept as SHA-256 of lower-case words, so this file does not contain them.
BANNED = {
    "4fa3d98068b1635fd976ff97129d0c1ee276ce56d722044a2f5720fd2aaf8a5e",
    "7dfb7aba85dcd4cff957fa7a147130a1e3f97aebda65cf429586e13f2f83ef4f",
    "fe14010b4fe83303852f0467c919ef9a7ca089b91e96e3aad7d426dd87079297",
    "5fcf9c99c9b561be0e3e4933d3063f235fb14e9a455af96e6489edbc9942e1e6",
    "27475dc24bb4369e58bb984ad166aefb9c8ca01b9bc414ea562814b16ee124d2",
    "3d1f2ae627a3560aebf3b9c4998e92b8dae4a19f350e6992e51513cb14fb113c",
    "2c6ed1182b4176016ebb10fdc541e61c92c45c8d37e04ec8481a5d398b6e460e",
    "b5a629184f98405ad2642d8df1b4e042c82038205ddeed6fb54ac8ad9a6c2eb7",
}
# Identifier patterns (letter + number) that must not appear as separate words.
IDS = re.compile(r"\b(?:I(?:[1-9]|1\d|20)|R(?:[1-9]|[12]\d|30)|d(?:[1-9]|1\d)|[NT]\d{1,3}|K[1-9]|Q(?:[1-9]|1[0-2])|L(?:[1-9]|1\d|2[0-6]))\b|\bN[F]-")
# Condition names (C and a digit) likewise, except in relations sourced only to Galley-Masanes, whose paper prints its conditions under these names.
CIDS = re.compile(r"\bC[1-5]\b")
PRINTED_C = {"GM1", "GM2"}

tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True, check=True).stdout.split("\n")
files = [ROOT / f for f in tracked if f and (ROOT / f).is_file()]
for f in files:
    rel = f.relative_to(ROOT)
    try:
        text = f.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        check(False, f"{rel}: binary file")
        continue
    check(f.suffix in {".json", ".html", ".md", ".py"} or f.name in {".gitignore", ".nojekyll", "LICENSE", "LICENSE-CC-BY-4.0"}, f"{rel}: unexpected file type")
    if str(rel) == "LICENSE":  # the copyright line names the owner; the rest is scanned
        text = re.sub(r"^Copyright \(c\) \d{4} .*$", "", text, count=1, flags=re.M)
    for word in re.findall(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", text.lower().replace("_", "-")):
        for part in {word, *word.split("-")}:
            check(hashlib.sha256(part.encode()).hexdigest() not in BANNED, f"{rel}: banned word")
    for m in IDS.finditer(text):
        check(False, f"{rel}: identifier {m[0]}")
    if rel.as_posix() == "data/edges.json":
        text = json.dumps([e for e in edges if not {s["key"] for s in e["sources"]} <= PRINTED_C], ensure_ascii=False)
    for m in CIDS.finditer(text):
        check(False, f"{rel}: identifier {m[0]}")

page = (ROOT / "index.html").read_text(encoding="utf-8")
for u in re.findall(r"https?://[^\s'\"<>)]*", page):
    check(u in {"https://arxiv.org/abs/", "https://doi.org/", "http://www.w3.org/2000/svg", "https://creativecommons.org/licenses/by/4.0/"}, f"index.html: unexpected address {u}")
check("@import" not in page and "@font-face" not in page and not re.search(r"<script[^>]+src=|<link[^>]+stylesheet", page), "index.html: external resource")

if errors:
    print("\n".join(dict.fromkeys(errors)))
    sys.exit(f"FAILED: {len(set(errors))} problem(s)")
# Formulations are the entries in the categories the atlas started with; the rest are related theories and tests, as the page header counts them.
FORM_CATS = {"textbook", "translation", "reading", "extra", "rival", "reconstruction"}
n_form = sum(n["category"] in FORM_CATS for n in nodes)
print(f"OK: {n_form} formulations, {len(nodes) - n_form} related theories and tests, {len(edges)} relations, {len(sources)} sources, {len(files)} files scanned")
