#!/usr/bin/env python3
"""Checks that the parts of the skill agree with each other.

The skill is one folder, skills/aiguillage: a method common to the three
tools, and one routing table per tool. Nothing but this script keeps them in
step:

1. every name SKILL.md or settings.md quotes exists in the three tables;
2. the tables list the same steps, described alike, and the same settings;
3. every cell holds a model and an effort that its table accepts;
4. SKILL.md and the folder name the same files, and Codex has its own;
5. SKILL.md is short enough to survive a compaction;
6. the header of SKILL.md is one that installers can read;
7. the two files of the Claude Code plugin are valid;
8. each README has a row for every line of the tables;
9. no file of the folder passes for the instructions of a project;
10. each table says where the settings of the user go;
11. the rules are numbered without a gap, SKILL.md cites only rules that
    exist, and each README gives their number.

A file that is missing or blank is a problem, whichever it is.

Run it from anywhere: python3 scripts/check.py
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAME = "aiguillage"
FOLDER = "skills/" + NAME
SKILL = FOLDER + "/SKILL.md"
SETTINGS = FOLDER + "/settings.md"
RULES = FOLDER + "/rules.md"
CODEX_AGENT = FOLDER + "/agents/openai.yaml"
MODES = ("low", "medium", "high")
# tool -> (value columns of its tables, whether a cell gives an effort)
TOOLS = {
    "claude-code": (MODES, True),
    "codex": (("every run",), True),
    "antigravity": (MODES, False),
}
# The Codex table advises no model for the session, so it has no such line,
# although SKILL.md quotes it for the two other tools.
ABSENT_FROM = {"codex": {"Recommended session"}}
# The other settings whose cells are models; the rest are counts and sentences.
MODEL_SETTINGS = ("Recommended session", "Move-up ceiling")
# The settings whose cells are counts, with the lowest that settings.md accepts.
NUMBER_SETTINGS = {"Parallel agents": 0, "Tries before moving up": 1}
# After a compaction Claude Code keeps only the first 5,000 tokens of a skill:
# beyond this size the end of the method would be lost in a long session.
SKILL_LIMIT = 18000
DESCRIPTION_LIMIT = 1024
# Codex finds this file by itself: the method has no reason to name it.
NOT_NAMED = {"SKILL.md", "agents/openai.yaml"}
READMES = ("README.md", "README.fr.md")
# On macOS and Windows, where the case of a name does not count, a tool that
# reads a file called like this loads it as the instructions of the project:
# a routing table named after its tool would be obeyed instead of read.
RESERVED = {"claude.md", "agents.md", "gemini.md"}
SEPARATOR = re.compile(r"\|\s*-{3,}")
# The only header values that every YAML reader takes as they are written.
QUOTED = re.compile(r'"(?:[^"\\]|\\["\\])*"')
PLAIN = re.compile(r"(?!.*(?::\s|:$|\s#))(?:[^\W_]|/).*")

errors = []


def fail(message):
    errors.append(message)


def table_path(tool):
    return f"{FOLDER}/routing/{tool}.md"


def read(name):
    path = ROOT / name
    if not path.is_file():
        fail(f"{name}: missing, add it")
        return ""
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        fail(f"{name}: empty, write its content")
        return ""
    return text


def without_frontmatter(text):
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5 :]
    return text


def tables(text):
    """The tables of a file, as (header, rows), each row a list of cells."""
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
            found.append((cells if header else [], current))
            if header:
                continue
        current.append(cells)
    return found


def rows_of(text, title):
    """The rows of the table whose first column is `title`, as dictionaries."""
    for header, rows in tables(text):
        if header and header[0] == title:
            return header, [dict(zip(header, row)) for row in rows]
    return [], []


def list_settings(text):
    """The settings a table file gives as a list: "- Journal: on"."""
    found = []
    for line in text.splitlines():
        key = re.match(r"- ([^:`|.,]{2,30}?) ?: (.*)", line)
        if key:
            found.append((key.group(1), key.group(2).strip()))
    return found


def list_keys(text):
    return {key for key, _ in list_settings(text)}


def table_names(text, title):
    return [row[title] for row in rows_of(text, title)[1]]


def line_names(text):
    """The names a table file defines: its steps and its other settings."""
    return list_keys(text).union(table_names(text, "Step"), table_names(text, "Setting"))


def quoted_names(text):
    text = without_frontmatter(text)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return set(re.findall(r'"([^"\n]+)"', text))


def headings(text):
    found = set()
    for line in without_frontmatter(text).splitlines():
        if line.startswith("#"):
            found.add(re.sub(r"^#+\s*(\d+\.\s*)?", "", line).strip())
    return found


def check_quotes(skill, settings, routings):
    own = headings(skill)
    for name in sorted(quoted_names(skill) - own):
        for tool, text in routings.items():
            if name not in line_names(text) | ABSENT_FROM.get(tool, set()):
                fail(
                    f'{table_path(tool)}: add the line "{name}", which SKILL.md '
                    "quotes, or correct the quote"
                )
    # settings.md talks about the tables, so their headings count too.
    for name in sorted(quoted_names(settings)):
        for tool, text in routings.items():
            known = line_names(text) | headings(text) | ABSENT_FROM.get(tool, set())
            if name not in known:
                fail(
                    f'{table_path(tool)}: add the line or heading "{name}", which '
                    "settings.md quotes, or correct the quote"
                )


def check_same_lines(routings):
    reference = "claude-code"
    if reference not in routings:
        return
    steps, settings = {}, {}
    for tool, text in routings.items():
        steps[tool] = [
            (row["Step"], row.get("What for")) for row in rows_of(text, "Step")[1]
        ]
        settings[tool] = {row["Setting"] for row in rows_of(text, "Setting")[1]}
    for tool in routings:
        path = table_path(tool)
        names = [name for name, _ in steps[tool]]
        expected = [name for name, _ in steps[reference]]
        if names != expected:
            differing = sorted(set(names) ^ set(expected))
            detail = ", ".join(differing) if differing else "the order"
            fail(f"{path}: list the same steps as claude-code.md, in order (differs: {detail})")
        purposes = dict(steps[reference])
        for name, purpose in steps[tool]:
            if name in purposes and purpose != purposes[name]:
                fail(f'{path}: give "{name}" the same "What for" as in claude-code.md')
        absent = ABSENT_FROM.get(tool, set())
        for name in sorted(settings[reference] - settings[tool] - absent):
            fail(f'{path}: add the setting "{name}", which claude-code.md has')
        for name in sorted(settings[tool] - settings[reference]):
            fail(f'{table_path(reference)}: add the setting "{name}", which {tool}.md has')
        # The list settings follow from the shape of the table: a single
        # column means there is no mode to choose a default for.
        wanted = {"Journal"}
        if len(TOOLS[tool][0]) > 1:
            wanted.add("Default mode")
        for name in sorted(wanted - list_keys(routings[tool])):
            fail(f'{path}: add the list line "- {name}: ..."')
        for name in sorted(list_keys(routings[tool]) - wanted):
            fail(f'{path}: remove the list line "{name}", which the other tables lack')


def accepted(text, label, end):
    """The values announced at the top of a table, after "label ... end:"."""
    found = re.search(label + r"\b[^\n]*?" + end + r":\s*((?:`[^`\n]+`(?:,\s*)?)+)", text)
    return set(re.findall(r"`([^`]+)`", found.group(1))) if found else set()


def check_cells(tool, text):
    path = table_path(tool)
    columns, has_effort = TOOLS[tool]
    models = accepted(text, "Models", "strongest")
    efforts = accepted(text, "Efforts", "highest")
    if not models:
        fail(f'{path}: announce "Models, from the cheapest to the strongest: ..." at the top')
        return
    if has_effort and not efforts:
        fail(f'{path}: announce "Efforts, from the lowest to the highest: ..." at the top')
        return
    models.update(re.findall(r"`([^`]+)` is accepted too", text))
    form = "a model and an effort" if has_effort else "a model alone"
    for title in ("Step", "Setting"):
        header, rows = rows_of(text, title)
        if not rows:
            fail(f'{path}: add the table whose first column is "{title}"')
            continue
        missing = [column for column in columns if column not in header]
        if missing:
            fail(f'{path}: add the column "{missing[0]}" to the "{title}" table')
            continue
        for row in rows:
            if title == "Setting" and row[title] not in MODEL_SETTINGS:
                continue
            for column in columns:
                cell = row.get(column, "")
                words = cell.replace("`", "").split()
                where = f'{path}: "{row[title]}", column {column}'
                if len(words) != (2 if has_effort else 1):
                    fail(f'{where}: write {form}, not "{cell}"')
                    continue
                if words[0] not in models:
                    fail(f'{where}: model "{words[0]}" is not in the list at the top')
                if has_effort and words[1] not in efforts:
                    fail(f'{where}: effort "{words[1]}" is not in the list at the top')


def check_values(tool, text):
    path = table_path(tool)
    for title in ("Step", "Setting"):
        names = table_names(text, title)
        for name in sorted({name for name in names if names.count(name) > 1}):
            fail(f'{path}: keep a single row "{name}" in the "{title}" table')
    modes = TOOLS[tool][0]
    for key, value in list_settings(text):
        if key == "Journal" and value not in ("on", "off"):
            fail(f'{path}: set "Journal" to on or off, not "{value}"')
        if key == "Default mode" and len(modes) > 1 and value not in modes:
            fail(f'{path}: set "Default mode" to one of {", ".join(modes)}, not "{value}"')
    header, rows = rows_of(text, "Setting")
    for row in rows:
        for column in header[1:]:
            if not row.get(column, "").strip():
                fail(f'{path}: "{row["Setting"]}", column {column}: write a value')
        lowest = NUMBER_SETTINGS.get(row["Setting"])
        if lowest is None:
            continue
        for column in header[1:]:
            cell = row.get(column, "")
            if not re.fullmatch(r"[0-9]+", cell) or int(cell) < lowest:
                fail(
                    f'{path}: "{row["Setting"]}", column {column}: '
                    f'write a whole number from {lowest}, not "{cell}"'
                )


def check_files(skill):
    folder = ROOT / FOLDER
    # Compared as strings: macOS would accept a name in the wrong case.
    present = set()
    for path in folder.rglob("*"):
        relative = path.relative_to(folder)
        if path.is_file() and not any(part.startswith(".") for part in relative.parts):
            present.add(relative.as_posix())
    body = re.sub(r"```.*?```", "", without_frontmatter(skill), flags=re.S)
    # A path that starts with "~" or "." belongs to the user, not to the folder.
    named = set(
        re.findall(r"`((?:[\w\-]+/)*[\w\-]+\.(?:md|yaml|yml|json|py|sh|txt))`", body)
    )
    for name in sorted(named - present):
        fail(f"{SKILL}: names {name}, add that file to the folder or correct the name")
    for name in sorted(present - named - NOT_NAMED):
        fail(f"{FOLDER}/{name}: name it in SKILL.md or delete it")


def check_rules(skill, rules):
    numbers = [int(found) for found in re.findall(r"^(\d+)\. \*\*", rules, re.M)]
    if not numbers or numbers != list(range(1, len(numbers) + 1)):
        fail(f"{RULES}: number the rules from 1, without a gap")
        return
    for cited in re.findall(r"\brules? (\d+(?:(?:, | to | and )\d+)*)", skill):
        for number in re.findall(r"\d+", cited):
            if int(number) not in numbers:
                fail(f"{SKILL}: cites rule {number}, but {RULES} stops at {numbers[-1]}")
    for name, word in zip(READMES, ("rules", "règles")):
        if f"{len(numbers)} {word}" not in read(name):
            fail(f"{name}: say that there are {len(numbers)} {word}")


def check_reserved():
    for path in sorted((ROOT / FOLDER).rglob("*")):
        if path.is_file() and path.name.lower() in RESERVED:
            name = path.relative_to(ROOT).as_posix()
            fail(f"{name}: rename it, tools load a file of that name as instructions")


def check_settings_place(tool, text):
    # The settings live in a neutral folder: the tools protect their own.
    wanted = f"~/.aiguillage/{tool}.md"
    lines = [line for line in text.splitlines() if "settings go in" in line]
    if not any(f"`{wanted}`" in line for line in lines):
        fail(f'{table_path(tool)}: write "Your own settings go in `{wanted}`" at the top')


def check_size(skill):
    if len(skill) >= SKILL_LIMIT:
        fail(f"{SKILL}: {len(skill)} characters, shorten it under {SKILL_LIMIT}")


def check_header(skill):
    end = skill.find("\n---\n", 4)
    if not skill.startswith("---\n") or end == -1:
        fail(f'{SKILL}: start with a header between two "---" lines')
        return
    values = {}
    # The first line of the header is the second one of the file.
    for number, line in enumerate(skill[4:end].split("\n"), 2):
        found = re.fullmatch(r"([A-Za-z][\w-]*): +(.*?) *", line)
        if not found:
            fail(f'{SKILL}: line {number}: write "key: value" on one line')
            continue
        key, value = found.groups()
        if key in values:
            fail(f'{SKILL}: line {number}: give "{key}" once')
        quoted = bool(QUOTED.fullmatch(value))
        values[key] = value[1:-1] if quoted else value
        # Installers skip the skill over this one even where YAML would not.
        if key == "description" and ": " in value:
            fail(f'{SKILL}: remove the ": " from the description, installers would skip the skill')
        elif not quoted and not PLAIN.fullmatch(value):
            fail(
                f'{SKILL}: line {number}: put the value of "{key}" between double quotes, '
                'or start it with a letter, a digit or "/" and remove ": " and " #"'
            )
    if values.get("name") != NAME:
        fail(f'{SKILL}: set "name: {NAME}" in the header')
    description = values.get("description", "")
    if not description:
        fail(f'{SKILL}: add a "description" line to the header')
    if len(description) > DESCRIPTION_LIMIT:
        fail(
            f"{SKILL}: description of {len(description)} characters, "
            f"shorten it to {DESCRIPTION_LIMIT}"
        )


def read_json(name):
    text = read(name)
    if not text:
        return None
    try:
        data = json.loads(text)
    except ValueError as error:
        fail(f"{name}: not valid JSON, correct it ({error})")
        return None
    if not isinstance(data, dict):
        fail(f"{name}: make it a JSON object")
        return None
    return data


def check_plugin():
    name = ".claude-plugin/plugin.json"
    plugin = read_json(name)
    if plugin is not None:
        if plugin.get("name") != NAME:
            fail(f'{name}: set "name" to "{NAME}"')
        if not re.fullmatch(r"\d+\.\d+\.\d+", str(plugin.get("version", ""))):
            fail(f'{name}: set "version" in the form 1.2.3')
    name = ".claude-plugin/marketplace.json"
    market = read_json(name)
    if market is not None:
        listed = market.get("plugins")
        if not isinstance(listed, list):
            listed = []
        ours = [e for e in listed if isinstance(e, dict) and e.get("name") == NAME]
        if not ours:
            fail(f'{name}: list a plugin named "{NAME}" under "plugins"')
        # The plugin is the repository itself.
        elif any(entry.get("source") != "./" for entry in ours):
            fail(f'{name}: set the "source" of "{NAME}" to "./"')


def check_readmes(routings):
    steps, settings = set(), set()
    for text in routings.values():
        steps.update(table_names(text, "Step"))
        settings.update(table_names(text, "Setting"), list_keys(text))
    for readme in READMES:
        text = read(readme)
        if not text:
            continue
        columns = []
        for _, rows in tables(text):
            cells = [row[0] for row in rows]
            # The French one gives the meaning of a name after it.
            if readme == "README.fr.md":
                cells = [re.sub(r"\s*\([^()]*\)$", "", cell) for cell in cells]
            columns.append({cell.lower() for cell in cells})
        # One table has to hold them all: the examples further down repeat
        # some names, and would hide a row removed from the description.
        for label, names in (("steps", steps), ("settings", settings)):
            wanted = {name.lower() for name in names}
            best = max(columns, key=lambda column: len(column & wanted), default=set())
            for name in sorted(names):
                if name.lower() not in best:
                    fail(f'{readme}: add the row "{name}" to the table of {label}')


def main():
    skill = read(SKILL)
    settings = read(SETTINGS)
    rules = read(RULES)
    read(CODEX_AGENT)
    routings = {}
    for tool in TOOLS:
        text = read(table_path(tool))
        if text:
            routings[tool] = text
    if skill:
        check_quotes(skill, settings, routings)
        check_files(skill)
        check_size(skill)
        check_header(skill)
    if skill and rules:
        check_rules(skill, rules)
    check_same_lines(routings)
    for tool, text in routings.items():
        check_cells(tool, text)
        check_values(tool, text)
        check_settings_place(tool, text)
    check_reserved()
    check_plugin()
    check_readmes(routings)


main()
if errors:
    for error in errors:
        print(f"check: {error}", file=sys.stderr)
    print(f"check: {len(errors)} problem(s)", file=sys.stderr)
    sys.exit(1)
print("check: the parts of the skill agree")
