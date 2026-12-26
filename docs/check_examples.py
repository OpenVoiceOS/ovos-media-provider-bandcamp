#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the source files.

Reads the sources as text and as syntax trees. It does not import the package.
Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_media_provider_bandcamp"
# rows that depend on the language fallback of ovos-spec-tools, not on a file here
FALLBACK = {"pt-BR": "pt-PT", "es-CO": "es-ES",
            "kab": None, "hi-IN": None, "bn-IN": None, "mwr": None}

errors = []


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def same(what, page, code):
    print(f"compared {what}")
    if page != code:
        errors.append(f"{what}: page {page!r} != source {code!r}")


def table(page, header):
    """The rows of the table that starts with the cells ``header``."""
    lines = text(page).splitlines()
    for i, line in enumerate(lines):
        if [c.strip() for c in line.strip("|").split("|")] == header:
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                rows.append([c.strip() for c in row.strip("|").split("|")])
            return rows
    errors.append(f"{page}: no table {header}")
    return []


def plain(cell):
    return cell.replace("`", "")


source = text("ovos_media_provider_bandcamp/__init__.py")
tree = ast.parse(source)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BandcampMediaProvider")
search = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "search")

# configuration keys and defaults
defaults = {n.args[0].value: ast.literal_eval(n.args[1]) for n in ast.walk(cls)
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "self.config.get"}
documented = {plain(k): json.loads(plain(v)) for k, v, _ in table("README.md", ["Key", "Default", "Effect"])}
# "enabled" is read by the plugin loader of ovos-plugin-manager
same("README configuration table", documented, {"enabled": True, **defaults})
block = re.search(r"```json\n(.*?)```", text("README.md"), re.S).group(1)
same("README mycroft.conf block",
     json.loads(block)["intents"]["ovos-ocp-pipeline-plugin"]["media_providers"],
     {"bandcamp": documented})

# entry point
points = tomllib.loads(text("pyproject.toml"))["project"]["entry-points"]["opm.media.provider"]
same("entry point name", list(points), ["bandcamp"])
same("class name in entry point", points["bandcamp"].split(":")[1], cls.name)

# README example
example = ast.parse(re.search(r"```python\n(.*?)```", text("README.md"), re.S).group(1))
imported = [a.name for n in example.body if isinstance(n, ast.ImportFrom)
            and n.module == "ovos_media_provider_bandcamp" for a in n.names]
same("README example import", imported, [cls.name])

# search parameters and defaults
names = [a.arg for a in search.args.args[1:] + search.args.kwonlyargs]
values = [ast.literal_eval(d) for d in search.args.defaults + search.args.kw_defaults if d is not None]
rows = table("docs/results.md", ["Parameter", "Default", "Use"])
same("parameter names", [plain(r[0]) for r in rows], names)
same("parameter defaults", [plain(r[1]) for r in rows],
     ["none, necessary", values[0], *[str(v) for v in values[1:]]])

# score and failure text
results = text("docs/results.md")
for what, page_text, code_text in (
        ("limit of a single match", "gives 0.9 at most", "0.9 * alone"),
        ("loss of the second text", "loses 0.01", "- i / 100"),
        ("log message", "`Bandcamp search failed`", 'LOG.exception("Bandcamp search failed")')):
    same(what, (page_text in results, code_text in source), (True, True))

# words of each language
words = {}
for voc in sorted(PACKAGE.glob("locale/*/bandcamp.voc")):
    first = voc.read_text(encoding="utf-8").splitlines()[0]
    words[voc.parent.name] = re.match(r"\(([^)]*)\) ", first).group(1).split("|")
rows = table("docs/requests.md", ["Language", "Words file", "Words before the name"])
listed = {plain(r[0]): (plain(r[1]), plain(r[2]).split(", ")) for r in rows}
same("languages with a file", sorted(set(words) - set(listed)), [])
same("languages without a file", sorted(set(listed) - set(words)), sorted(FALLBACK))
for lang, (file, found) in listed.items():
    expected = lang if lang in words else FALLBACK.get(lang)
    same(f"words file of {lang}", file, expected or "not supported, uses en-US")
    same(f"words of {lang}", found, words.get(expected or "en-US"))

# request examples against the test cases
tests = ast.parse(text("test/test_spoken_requests.py"))
function = next(n for n in tests.body if isinstance(n, ast.FunctionDef)
                and n.name == "test_the_name_of_the_service_is_not_searched")
cases = {(lang, title): query for lang, title, query in ast.literal_eval(function.decorator_list[0].args[1])}
for lang, title, query in table("docs/requests.md", ["Language", "Text that the plugin gets", "First text searched"]):
    key = (plain(lang), plain(title))
    same(f"request {key}", None if query == "no search" else plain(query), cases.get(key, "no such test case"))
same("title that holds the name", '"bandcamp sessions"\n        gives itself and "sessions"' in source, True)

# every page is in the index
index = text("docs/index.md")
same("pages missing from the index",
     [p.name for p in sorted((ROOT / "docs").glob("*.md")) if p.name != "index.md" and f"({p.name})" not in index], [])

for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
