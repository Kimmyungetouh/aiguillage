#!/usr/bin/env python3
"""Checks that the copies of the skill agree with each other.

The skill exists for three tools and in two languages, kept by hand. This
script catches the drift between them:

1. every line name a SKILL.md quotes exists in the table next to it;
2. the French and English files of a tool have the same structure;
3. the French and English tables of a tool hold the same models and values;
4. the Claude Code and Gemini tables of a language have the same steps;
5. each README names every line of the tables of its language.

Run it from anywhere: python3 scripts/check.py
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ("claude", "codex", "gemini")
# language -> (folder, table file, README, pattern of a quoted name)
LANGUAGES = {
    "en": ("", "routing.md", "README.md", r'"([^"\n]{2,40})"'),
    "fr": ("fr", "repartition.md", "README.fr.md", r"« ([^»\n]{2,40}) »"),
}
VALUE = re.compile(r"`?[a-z0-9_.\-]+`?( (low|medium|high|xhigh|max|ultra))?")
SEPARATOR = re.compile(r"\|\s*-{3,}")

errors = []


def fail(message):
    errors.append(message)


def read(*parts):
    path = ROOT.joinpath(*[p for p in parts if p])
    if not path.is_file():
        fail(f"{path.relative_to(ROOT)}: missing")
        return ""
    return path.read_text(encoding="utf-8")


def without_frontmatter(text):
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5 :]
    return text


def tables(text):
    """The tables of a file: a list of tables, each a list of rows of cells."""
    found, current = [], None
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            current = None
            continue
        if SEPARATOR.match(line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        header = index + 1 < len(lines) and SEPARATOR.match(lines[index + 1])
        if header or current is None:
            current = []
            found.append(current)
            if header:
                continue
        current.append(cells)
    return found


def line_names(text):
    """The names a table file defines: first cells, and the keys of its list."""
    names = {row[0] for table in tables(text) for row in table}
    for line in text.splitlines():
        key = re.match(r"- ([^:`|.,]{2,30}?) ?: ", line)
        if key:
            names.add(key.group(1))
    return names


def quoted_names(skill, pattern):
    text = without_frontmatter(skill)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return set(re.findall(pattern, text))


def headings(skill):
    found = set()
    for line in without_frontmatter(skill).splitlines():
        if line.startswith("#"):
            found.add(re.sub(r"^#+\s*(\d+\.\s*)?", "", line).strip())
    return found


def shape(text):
    lines = text.splitlines()
    return {
        "lines": len(lines),
        "headings": sum(line.startswith("#") for line in lines),
        "list items": sum(bool(re.match(r"\s*(- |\d+\. )", line)) for line in lines),
        "table rows": sum(line.startswith("|") for line in lines),
    }


def values(text):
    """The cells that hold a setting, row by row, prices left aside."""
    rows = []
    for table in tables(text):
        for row in table:
            if any("$" in cell for cell in row):
                continue
            rows.append([cell for cell in row[1:] if VALUE.fullmatch(cell)])
    return rows


def main():
    skills, routings = {}, {}
    for language, (folder, table_file, _, _) in LANGUAGES.items():
        for tool in TOOLS:
            skills[language, tool] = read(folder, tool, "SKILL.md")
            routings[language, tool] = read(folder, tool, table_file)
    if errors:
        return

    # 1. Quoted line names exist in the table.
    for (language, tool), skill in skills.items():
        folder, table_file, _, pattern = LANGUAGES[language]
        known = line_names(routings[language, tool]) | headings(skill)
        for name in sorted(quoted_names(skill, pattern) - known):
            where = "/".join(p for p in (folder, tool, "SKILL.md") if p)
            fail(f'{where}: quotes "{name}", which is not a line of {table_file}')

    # 2 and 3. French and English agree.
    for tool in TOOLS:
        for label, files in (("SKILL.md", skills), ("table", routings)):
            english, french = shape(files["en", tool]), shape(files["fr", tool])
            for measure in english:
                if english[measure] != french[measure]:
                    fail(
                        f"{tool} {label}: {english[measure]} {measure} in English, "
                        f"{french[measure]} in French"
                    )
        if values(routings["en", tool]) != values(routings["fr", tool]):
            fail(f"{tool} table: the English and French cells do not hold the same values")

    # 4. Claude Code and Gemini have the same steps.
    for language in LANGUAGES:
        steps = {
            tool: [row[0] for row in (tables(routings[language, tool]) or [[]])[0]]
            for tool in ("claude", "gemini")
        }
        if steps["claude"] != steps["gemini"]:
            fail(f"{language}: the Claude Code and Gemini tables do not list the same steps")

    # 5. Each README names every line.
    for language, (_, _, readme_file, _) in LANGUAGES.items():
        readme = read(readme_file).lower()
        for tool in TOOLS:
            for name in sorted(line_names(routings[language, tool])):
                if name.lower() not in readme:
                    fail(f'{readme_file}: does not mention "{name}" ({tool} table)')


main()
if errors:
    for error in errors:
        print(f"check: {error}", file=sys.stderr)
    print(f"check: {len(errors)} problem(s)", file=sys.stderr)
    sys.exit(1)
print("check: the copies of the skill agree")
