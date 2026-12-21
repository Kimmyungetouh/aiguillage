#!/usr/bin/env python3
"""Measures what a run of the aiguillage skill consumed in Claude Code.

Claude Code keeps a transcript of every session on this machine, with the
tokens of each answer and one file per sub-agent. This script reads them and
shows, for a run of /aiguillage, what the session and each agent consumed and
what it costs at the prices of the routing table. It writes nothing.

    python3 scripts/measure.py                the last run in this project
    python3 scripts/measure.py --list         the sessions of this project
    python3 scripts/measure.py 1a2b3c4d:2     run 2 of the session 1a2b3c4d
    python3 scripts/measure.py 1a2b 9f8e:whole    two measures, then compared

A reference is SESSION[:RUN]. SESSION is the start of a session id or the path
of a transcript. RUN is a number, `last` (the default), `all` (every run, one
by one) or `whole` (the whole session, for a task led without the skill).

A run starts where the skill is called and ends at the next call or at the end
of the session. What the transcripts do not hold is not counted: the side
calls of Claude Code (titles, the check of the auto mode). The time of the
session is the time of its turns; the time of an agent leaves out the pauses
of more than ten minutes, when it waits to be taken up again.

Claude Code only: Codex and Gemini keep their transcripts in other formats.
"""

import argparse
import datetime
import json
import os
import pathlib
import re
import sys

SKILL = "aiguillage"
HERE = pathlib.Path(__file__).resolve().parent
# What a cached token costs, as a multiple of the input price: written for
# five minutes, written for one hour, read. Change them with --cache-rates.
CACHE_RATES = (1.25, 2.0, 0.1)
FIELDS = ("input", "cache write 5m", "cache write 1h", "cache read", "output")
# A longer silence in the transcript of an agent is an agent waiting to be
# taken up again, not an agent at work: it is left out of its time.
PAUSE = 600
PRICE_ROW = re.compile(r"^\|\s*`?([A-Za-z0-9_.\-]+)`?\s*\|([^|/]*\$[^|/]*)/([^|/]*\$[^|]*)\|")
NUMBER = re.compile(r"[0-9]+(?:[.,][0-9]+)?")


def fail(message):
    print(f"measure: {message}", file=sys.stderr)
    sys.exit(1)


def config_dir():
    return pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude")


# ------------------------------------------------------------------ transcripts


def rows_of(path):
    """The rows of a transcript. A line cut short by a running session is skipped."""
    with open(path, encoding="utf-8", errors="replace") as lines:
        for line in lines:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                yield row


def usage_of(message):
    """The tokens of an answer, in the order of FIELDS."""

    def one(part):
        split = part.get("cache_creation") or {}
        five = split.get("ephemeral_5m_input_tokens") or 0
        hour = split.get("ephemeral_1h_input_tokens") or 0
        written = part.get("cache_creation_input_tokens") or 0
        if five + hour < written:
            five = written - hour
        return [
            part.get("input_tokens") or 0,
            five,
            hour,
            part.get("cache_read_input_tokens") or 0,
            part.get("output_tokens") or 0,
        ]

    usage = message.get("usage") or {}
    top = one(usage)
    parts = [one(part) for part in usage.get("iterations") or [] if isinstance(part, dict)]
    if not parts:
        return top
    # Some rows hold their figures only in `iterations`, with zeros above.
    return [max(a, b) for a, b in zip(top, (sum(column) for column in zip(*parts)))]


def moment(row):
    stamp = row.get("timestamp")
    if not isinstance(stamp, str):
        return None
    try:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None


class Transcript:
    """One file: the answers it holds and the agents it started."""

    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.calls = []  # (row index, model, effort, tokens)
        self.launches = {}  # id of the tool call that started an agent -> row index
        self.invocations = []  # (row index, moment) of each call of the skill
        self.turns = []  # (row index, milliseconds) of each finished turn
        self.first = self.last = None
        self.active = 0.0  # seconds at work, the pauses left out
        seen, previous = set(), None
        for index, row in enumerate(rows_of(self.path)):
            when = moment(row)
            if when:
                self.first = min(self.first or when, when)
                self.last = max(self.last or when, when)
                if previous and 0 < (when - previous).total_seconds() <= PAUSE:
                    self.active += (when - previous).total_seconds()
                previous = when
            kind = row.get("type")
            message = row.get("message") if isinstance(row.get("message"), dict) else {}
            if kind == "user" and isinstance(row.get("invokedSkill"), dict):
                name = str(row["invokedSkill"].get("name", ""))
                if name.split(":")[-1] == SKILL:
                    self.invocations.append((index, when))
            elif kind == "system" and row.get("subtype") == "turn_duration":
                self.turns.append((index, row.get("durationMs") or 0))
            elif kind == "assistant" and message:
                content = message.get("content")
                for block in content if isinstance(content, list) else []:
                    if (
                        isinstance(block, dict)
                        and block.get("type") == "tool_use"
                        and block.get("name") in ("Agent", "Task")
                    ):
                        self.launches.setdefault(block.get("id"), index)
                # One answer is stored as several rows that repeat its usage.
                key = message.get("id") or row.get("uuid")
                if "usage" not in message or key in seen:
                    continue
                seen.add(key)
                tokens = usage_of(message)
                if any(tokens):
                    model = message.get("model") or "?"
                    self.calls.append((index, model, row.get("effort") or "", tokens))


class Agent:
    def __init__(self, transcript, meta):
        self.transcript = transcript
        self.description = str(meta.get("description") or "")
        self.effort = str(meta.get("effort") or "")
        self.tool_use = meta.get("toolUseId")
        self.kind = str(meta.get("agentType") or "")
        self.started_at = None  # row index in the session, set by Session


class Session:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.id = self.path.stem
        self.main = Transcript(self.path)
        self.agents = []
        folder = self.path.with_suffix("") / "subagents"
        for file in sorted(folder.glob("agent-*.jsonl")) if folder.is_dir() else []:
            meta = {}
            meta_file = file.with_name(file.stem + ".meta.json")
            if meta_file.is_file():
                try:
                    meta = json.loads(meta_file.read_text(encoding="utf-8"))
                except ValueError:
                    meta = {}
            self.agents.append(Agent(Transcript(file), meta if isinstance(meta, dict) else {}))
        # An agent belongs to the run in which the session started it; an
        # agent started by another agent follows its parent.
        pending = True
        while pending:
            pending = False
            for agent in self.agents:
                if agent.started_at is not None:
                    continue
                if agent.tool_use in self.main.launches:
                    agent.started_at = self.main.launches[agent.tool_use]
                    pending = True
                    continue
                for parent in self.agents:
                    if parent.started_at is not None and agent.tool_use in parent.transcript.launches:
                        agent.started_at = parent.started_at
                        pending = True
                        break

    def windows(self):
        """One (start, end, moment) per run of the skill, in row indexes."""
        starts = self.main.invocations
        ends = [index for index, _ in starts[1:]] + [float("inf")]
        return [(index, end, when) for (index, when), end in zip(starts, ends)]


LOADED = {}


def load(path):
    """A session, read once however many times it is asked for."""
    path = pathlib.Path(path).resolve()
    if path not in LOADED:
        LOADED[path] = Session(path)
    return LOADED[path]


# ----------------------------------------------------------------------- tables


def table_files(given):
    if given:
        return [pathlib.Path(given)]
    installed = config_dir() / "skills" / SKILL
    return [
        installed / "routing.md",
        installed / "repartition.md",
        HERE.parent / "claude" / "routing.md",
        HERE.parent / "fr" / "claude" / "repartition.md",
    ]


def read_prices(files):
    """The prices of the first table that gives some: name -> (input, output)."""
    for file in files:
        if not file.is_file():
            continue
        prices = {}
        for line in file.read_text(encoding="utf-8").splitlines():
            row = PRICE_ROW.match(line)
            if not row:
                continue
            both = [NUMBER.search(row.group(2)), NUMBER.search(row.group(3))]
            if all(both):
                prices[row.group(1).lower()] = tuple(
                    float(found.group(0).replace(",", ".")) for found in both
                )
        if prices:
            return prices, file
    return {}, None


def plain(text):
    text = text.replace("\u2019", "'").replace("\u00a0", " ").lower()
    return re.sub(r"\s+", " ", re.sub(r"\s*:\s*", ": ", text)).strip()


def read_steps(files):
    """The line names of the tables, the longest first."""
    names = set()
    for file in files:
        if not file.is_file():
            continue
        in_table = False
        for line in file.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|"):
                if in_table:
                    break
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if in_table and cells and not set(cells[0]) <= set("-: "):
                names.add(cells[0])
            in_table = True
    return sorted(names, key=len, reverse=True)


def step_of(description, steps):
    """The line name a description starts with, and what follows it."""
    text = description.replace("\u2019", "'").replace("\u00a0", " ")
    for name in steps:
        parts = [r"\s+".join(re.escape(word) for word in part.split()) for part in plain(name).split(":")]
        found = re.match(r"\s*" + r"\s*:\s*".join(parts), text, re.IGNORECASE)
        if found:
            return name, description[found.end() :].lstrip(" :,\u2014-")
    return "", description


def short_name(model, prices):
    """`claude-sonnet-5-5` -> `sonnet`, when the table knows this name."""
    lowered = model.lower()
    known = [name for name in prices if name in lowered]
    return max(known, key=len) if known else model


def cost_of(tokens, model, prices, rates):
    name = short_name(model, prices)
    if name not in prices:
        return None
    price_in, price_out = prices[name]
    weights = (1.0, rates[0], rates[1], rates[2])
    paid_in = sum(count * weight for count, weight in zip(tokens[:4], weights))
    return (paid_in * price_in + tokens[4] * price_out) / 1_000_000


# ---------------------------------------------------------------------- measure


def add(total, tokens):
    return [a + b for a, b in zip(total, tokens)]


def line(step, what, calls, prices, rates, seconds=None, agent=False):
    """A line of the report, from (model, effort, tokens) triples."""
    tokens = [0] * len(FIELDS)
    cost, unpriced = 0.0, False
    models, efforts = [], []
    for model, effort, used in calls:
        tokens = add(tokens, used)
        price = cost_of(used, model, prices, rates)
        if price is None:
            unpriced = True
        else:
            cost += price
        name = short_name(model, prices)
        if name not in models:
            models.append(name)
        if effort and effort not in efforts:
            efforts.append(effort)
    return {
        "step": step,
        "what": what,
        "agent": agent,
        "model": "+".join(models),
        "effort": "+".join(efforts),
        "calls": len(calls),
        "tokens": dict(zip(FIELDS, tokens)),
        "cost": None if unpriced and not cost else cost,
        "partial": unpriced,
        "seconds": seconds,
    }


def measure(session, label, start, end, when, prices, steps, rates, whole=False):
    lines = []
    by_model = {}
    for index, model, effort, tokens in session.main.calls:
        if start <= index < end:
            by_model.setdefault(model, []).append((model, effort, tokens))
    turn_seconds = sum(ms for index, ms in session.main.turns if start <= index < end) / 1000
    for position, (model, calls) in enumerate(by_model.items()):
        lines.append(
            line("Session", "", calls, prices, rates, turn_seconds if position == 0 else None)
        )
    for agent in session.agents:
        inside = agent.started_at is not None and start <= agent.started_at < end
        if not (inside or (whole and agent.started_at is None)):
            continue
        script = agent.transcript
        calls = [(model, agent.effort or effort, tokens) for _, model, effort, tokens in script.calls]
        seconds = script.active
        step, what = step_of(agent.description, steps)
        lines.append(line(step, what, calls, prices, rates, seconds, agent=True))

    def total(chosen):
        tokens = [0] * len(FIELDS)
        for item in chosen:
            tokens = add(tokens, item["tokens"].values())
        return {
            "tokens": dict(zip(FIELDS, tokens)),
            "cost": sum(item["cost"] or 0 for item in chosen),
            "calls": sum(item["calls"] for item in chosen),
        }

    agents = [item for item in lines if item["agent"]]
    everything = total(lines)
    of_session = total([item for item in lines if not item["agent"]])
    return {
        "label": label,
        "session": session.id,
        "started": when.astimezone().strftime("%Y-%m-%d %H:%M") if when else "",
        "lines": lines,
        "agents": len(agents),
        "session_total": of_session,
        "agents_total": total(agents),
        "total": everything,
        "session_share": of_session["cost"] / everything["cost"] if everything["cost"] else None,
        "session_seconds": turn_seconds,
        "partial": any(item["partial"] for item in lines),
    }


# ----------------------------------------------------------------------- report


def tokens_text(count):
    return f"{count:,}"


def cost_text(cost, partial=False):
    if cost is None:
        return "?"
    text = f"${cost:.2f}" if cost >= 1 else f"${cost:.3f}"
    return text + "+?" if partial else text


def time_text(seconds):
    if not seconds:
        return ""
    if seconds < 90:
        return f"{seconds:.0f} s"
    return f"{seconds / 60:.0f} min" if seconds >= 600 else f"{seconds / 60:.1f} min"


def table(header, rows, right):
    """A Markdown table whose columns line up in a terminal."""
    widths = [max(len(str(row[i])) for row in [header] + rows) for i in range(len(header))]

    def render(row):
        cells = [
            str(cell).rjust(width) if i in right else str(cell).ljust(width)
            for i, (cell, width) in enumerate(zip(row, widths))
        ]
        return "| " + " | ".join(cells) + " |"

    rule = "|" + "|".join(
        "-" * (width + 1) + ":" if i in right else "-" * (width + 2)
        for i, width in enumerate(widths)
    ) + "|"
    return "\n".join([render(header), rule] + [render(row) for row in rows])


def cut(text, width=44):
    text = " ".join(text.split())
    return text if len(text) <= width else text[: width - 1] + "…"


def report(result):
    title = f"## {result['label']}"
    if result["started"]:
        title += f", started {result['started']}"
    print(f"{title}, {result['agents']} agent(s)\n")
    header = ["Step", "What", "Model", "Effort", "Calls", "Input", "Cache write", "Cache read", "Output", "Cost", "Time"]
    rows = []
    for item in result["lines"] + [dict(result["total"], step="Total")]:
        tokens = item["tokens"]
        rows.append(
            [
                item["step"] or "—",
                cut(item.get("what", "")),
                item.get("model", ""),
                item.get("effort", ""),
                item["calls"],
                tokens_text(tokens["input"]),
                tokens_text(tokens["cache write 5m"] + tokens["cache write 1h"]),
                tokens_text(tokens["cache read"]),
                tokens_text(tokens["output"]),
                cost_text(item["cost"], item.get("partial", result["partial"])),
                time_text(item.get("seconds")),
            ]
        )
    print(table(header, rows, right={4, 5, 6, 7, 8, 9, 10}))

    agents = [item for item in result["lines"] if item["agent"]]
    groups = {}
    for item in agents:
        groups.setdefault((item["step"], item["model"]), []).append(item)
    if any(step for step, _ in groups):
        print("\nBy step and model:\n")
        rows = [
            [
                step or "—",
                model,
                len(items),
                tokens_text(sum(item["tokens"]["output"] for item in items)),
                cost_text(sum(item["cost"] or 0 for item in items)),
            ]
            for (step, model), items in sorted(groups.items(), key=lambda g: -sum(i["cost"] or 0 for i in g[1]))
        ]
        print(table(["Step", "Model", "Agents", "Output", "Cost"], rows, right={2, 3, 4}))
    elif agents:
        print(
            "\nNo agent description starts with a line name of the table, so the steps "
            "cannot be told apart. The skill names them in its current version."
        )
    if result["session_share"] is not None:
        print(
            f"\nThe session itself is {result['session_share']:.0%} of the cost "
            f"({cost_text(result['session_total']['cost'])} of {cost_text(result['total']['cost'])})."
        )


def compare(results):
    print("## Compared\n")
    rows = [
        [
            result["label"],
            result["agents"],
            cost_text(result["session_total"]["cost"]),
            cost_text(result["agents_total"]["cost"]),
            cost_text(result["total"]["cost"], result["partial"]),
            tokens_text(result["total"]["tokens"]["output"]),
            time_text(result["session_seconds"]),
        ]
        for result in results
    ]
    header = ["Measure", "Agents", "Session", "Agents cost", "Total", "Output", "Session time"]
    print(table(header, rows, right={1, 2, 3, 4, 5, 6}))
    print("\nThe cost says nothing of the result: run the tests of each version too.")


# ------------------------------------------------------------------------- main


def project_folders(project):
    root = config_dir() / "projects"
    seen = []
    for path in (pathlib.Path(project).absolute(), pathlib.Path(project).resolve()):
        folder = root / re.sub(r"[^A-Za-z0-9]", "-", str(path))
        if folder.is_dir() and folder not in seen:
            seen.append(folder)
    return seen


def sessions_of(project):
    files = [file for folder in project_folders(project) for file in folder.glob("*.jsonl")]
    return sorted(files, key=lambda file: file.stat().st_mtime)


def find_session(reference, project):
    path = pathlib.Path(reference).expanduser()
    if path.is_file():
        return path
    found = [file for file in sessions_of(project) if file.stem.startswith(reference)]
    if not found:
        found = list((config_dir() / "projects").glob(f"*/{reference}*.jsonl"))
    if len(found) == 1:
        return found[0]
    if not found:
        fail(f"no session starts with {reference!r}; see --list")
    fail(f"{len(found)} sessions start with {reference!r}; give more of the id")


def results_for(reference, project, prices, steps, rates):
    if pathlib.Path(reference).expanduser().is_file():
        name, run = reference, ""
    else:
        name, _, run = reference.rpartition(":") if ":" in reference else (reference, "", "")
    session = load(find_session(name, project))
    windows = session.windows()
    tag = session.id[:8]
    run = run or ("last" if windows else "whole")
    if run == "whole":
        when = session.main.first
        return [measure(session, f"{tag} whole session", 0, float("inf"), when, prices, steps, rates, True)]
    if not windows:
        fail(f"the session {tag} never calls /{SKILL}; measure it with {tag}:whole")
    if run == "all":
        chosen = list(range(len(windows)))
    elif run == "last":
        chosen = [len(windows) - 1]
    elif run.isdigit() and 1 <= int(run) <= len(windows):
        chosen = [int(run) - 1]
    else:
        fail(f"the session {tag} has {len(windows)} run(s); {run!r} is not one of them")
    return [
        measure(session, f"{tag} run {n + 1}", *windows[n], prices, steps, rates) for n in chosen
    ]


def list_sessions(project):
    files = sessions_of(project)
    if not files:
        fail(f"no session of Claude Code found for {project}")
    rows = []
    for file in files:
        session = load(file)
        last = session.main.last
        rows.append(
            [
                session.id[:8],
                last.astimezone().strftime("%Y-%m-%d %H:%M") if last else "",
                len(session.main.invocations),
                len(session.agents),
            ]
        )
    print(table(["Session", "Last activity", f"Runs of /{SKILL}", "Agents"], rows, right={2, 3}))


def main():
    parser = argparse.ArgumentParser(
        description=f"Measures what a run of the {SKILL} skill consumed in Claude Code.",
        epilog="A reference is SESSION[:RUN]: the start of a session id or the path of a "
        "transcript, then a run number, `last`, `all` or `whole`.",
    )
    parser.add_argument("references", nargs="*", metavar="SESSION[:RUN]")
    parser.add_argument("--project", default=os.getcwd(), help="folder of the project (default: here)")
    parser.add_argument("--list", action="store_true", help="list the sessions of the project")
    parser.add_argument("--prices", metavar="FILE", help="routing table that holds the prices")
    parser.add_argument(
        "--cache-rates",
        metavar="W5,W1,R",
        help="price of a cached token as a multiple of the input price: written for 5 min, "
        f"written for 1 h, read (default: {','.join(str(rate) for rate in CACHE_RATES)})",
    )
    parser.add_argument("--json", action="store_true", help="print the measures as JSON")
    options = parser.parse_args()

    if options.list:
        list_sessions(options.project)
        return
    rates = CACHE_RATES
    if options.cache_rates:
        try:
            rates = tuple(float(rate) for rate in options.cache_rates.split(","))
        except ValueError:
            rates = ()
        if len(rates) != 3:
            fail("--cache-rates takes three numbers: W5,W1,R")
    files = table_files(options.prices)
    prices, price_file = read_prices(files)
    steps = read_steps(files)

    references = options.references
    if not references:
        files_here = sessions_of(options.project)
        if not files_here:
            fail(f"no session of Claude Code found for {options.project}; give a transcript")
        with_runs = [file for file in files_here if load(file).main.invocations]
        references = [str((with_runs or files_here)[-1])]
    results = []
    for reference in references:
        results.extend(results_for(reference, options.project, prices, steps, rates))

    if options.json:
        print(json.dumps({"prices": str(price_file or ""), "cache_rates": rates, "measures": results}, indent=2))
        return
    for result in results:
        report(result)
        print()
    if len(results) > 1:
        compare(results)
        print()
    if price_file:
        print(
            f"Prices: {price_file}. A cached token is counted at {rates[0]} (written for "
            f"5 min), {rates[1]} (written for 1 h) and {rates[2]} (read) times the input price."
        )
        print("These are API prices: under a subscription they compare runs, they are not a bill.")
    else:
        print("No price table found: give one with --prices to get costs.")
    if any(result["partial"] for result in results):
        print("+? marks a cost that leaves out a model the price table does not name.")


if __name__ == "__main__":
    main()
