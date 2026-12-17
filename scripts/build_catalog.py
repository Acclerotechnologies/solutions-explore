#!/usr/bin/env python3
"""Build data/catalog.json from content/solutions/*.md, content/blog/*.md and data/offerings.json.

Usage:  python3 scripts/build_catalog.py          # rebuild
        python3 scripts/build_catalog.py --check  # fail if catalog.json is out of date

No third-party packages needed. Front matter is a simple `key: value` block between
`---` lines; values may be bare text or JSON-quoted strings.
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOLUTION_FIELDS = ["title", "slug", "type", "kpi", "summary", "industry", "offering", "source_url"]
BLOG_FIELDS = ["title", "slug", "date", "summary", "offering", "source_url"]
REQUIRED = {"solutions": ["title", "summary", "industry", "offering", "source_url"],
            "blog": ["title", "date", "summary", "offering", "source_url"]}


def parse_front_matter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing front matter")
    try:
        end = next(i for i, l in enumerate(lines[1:], 1) if l.strip() == "---")
    except StopIteration:
        raise ValueError(f"{path}: front matter is not closed with ---")
    data = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith('"'):
            value = json.loads(value)
        data[key.strip()] = value
    data.setdefault("slug", path.stem)
    return data


def load(kind, fields, offerings):
    items, errors = [], []
    for path in sorted((ROOT / "content" / kind).glob("*.md")):
        d = parse_front_matter(path)
        for f in REQUIRED[kind]:
            if not d.get(f):
                errors.append(f"{path.name}: missing '{f}'")
        if d.get("offering") and d["offering"] not in offerings:
            errors.append(f"{path.name}: unknown offering '{d['offering']}'")
        if kind == "blog" and d.get("date"):
            try:
                date.fromisoformat(d["date"])
            except ValueError:
                errors.append(f"{path.name}: date must be YYYY-MM-DD")
        items.append({f: d.get(f, "") for f in fields})
    return items, errors


def build():
    offerings = json.loads((ROOT / "data" / "offerings.json").read_text(encoding="utf-8"))
    names = {o["name"] for o in offerings}
    solutions, e1 = load("solutions", SOLUTION_FIELDS, names)
    blog, e2 = load("blog", BLOG_FIELDS, names)
    slugs = [s["slug"] for s in solutions] + [b["slug"] for b in blog]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    errors = e1 + e2 + [f"duplicate slug '{s}'" for s in sorted(dupes)]
    if errors:
        sys.exit("Catalog errors:\n  " + "\n  ".join(errors))
    solutions.sort(key=lambda s: s["title"].lower())
    blog.sort(key=lambda b: (b["date"], b["title"]), reverse=True)
    return {
        "source": "https://www.acclerotech.com",
        "counts": {"solutions": len(solutions), "blog": len(blog), "offerings": len(offerings)},
        "offerings": offerings,
        "solutions": solutions,
        "blog": blog,
    }


def main():
    out = ROOT / "data" / "catalog.json"
    text = json.dumps(build(), indent=2, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            sys.exit("data/catalog.json is out of date: run python3 scripts/build_catalog.py")
        print("catalog.json is up to date")
        return
    out.write_text(text, encoding="utf-8")
    c = json.loads(text)["counts"]
    print(f"Wrote {out.relative_to(ROOT)}: {c['solutions']} solutions, {c['blog']} posts, {c['offerings']} offerings")


if __name__ == "__main__":
    main()
