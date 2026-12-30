#!/usr/bin/env python3
"""Does a task cost less with the skill than without it, for the same quality?

Runs the comparison cases with `claude plugin eval`, then judges each run with
the hidden tests of its case and measures what it consumed. The graders of the
eval cannot run a command, hence this second pass over the kept folders.

    python3 evals/compare.py                          one run per side, both cases
    python3 evals/compare.py --case discount-codes --runs 3 --max-cost 40
    python3 evals/compare.py --from evals/results/compare-....json

Every run is a real, paid model call. With --from nothing is called: the runs
of an earlier result are judged again from their kept folders.

The hidden tests execute code written by a model, on this machine, as you. They
get a throwaway copy, a throwaway HOME and a bare environment, not a sandbox.
"""

import argparse
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

EVALS = pathlib.Path(__file__).resolve().parent
REPO = EVALS.parent
CASES = EVALS / "compare"
ARMS = ("with", "without")
# Left out of the judged copy: history, caches and the notes of the tools.
SKIPPED = {".git", "__pycache__", ".claude", ".aiguillage"}
SUITE_TIMEOUT = 900

# Runs in its own process. The count goes to a file because the code under test
# may print anything.
RUNNER = """
import json, sys, unittest

class Count(unittest.TextTestResult):
    passed = 0
    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1

suite = unittest.defaultTestLoader.discover(sys.argv[1], top_level_dir=sys.argv[1])
total = suite.countTestCases()
result = unittest.TextTestRunner(resultclass=Count, stream=sys.stderr).run(suite)
with open(sys.argv[2], "w") as out:
    json.dump({"passed": result.passed, "total": total}, out)
"""


def fail(message):
    print("compare: {}".format(message), file=sys.stderr)
    sys.exit(1)


def run_eval(options):
    """Makes the runs and returns the path of their result."""
    if not shutil.which("claude"):
        fail("`claude` is not in the PATH: install Claude Code, or judge an earlier result with --from")
    results = EVALS / "results"
    results.mkdir(exist_ok=True)
    target = results / "compare-{}.json".format(time.strftime("%Y%m%d-%H%M%S"))
    command = [
        "claude", "plugin", "eval", str(REPO),
        "--tag", "compare",
        "--ablation", "with-without",
        "--runs", str(options.runs),
        "--max-cost-usd", str(options.max_cost),
        "--model", options.model,
        "--concurrency", str(options.jobs),
        "--scaffold", "--keep-temp", "--no-publish", "--trust-plugin",
        "--json", str(target),
    ]
    if options.case:
        command += ["--case", options.case]
    command += ["--allow-tools", "Bash", "Write", "Edit"]
    print("Running: {}".format(" ".join(command)), file=sys.stderr)
    # A non zero status is normal here: a case below the threshold gives one.
    status = subprocess.call(command)
    if not target.is_file():
        fail("claude plugin eval left no result (exit status {})".format(status))
    return target


def plain_files(folder, names):
    """What copytree must leave out. Links are dropped: they could point anywhere."""
    left_out = []
    for name in names:
        mode = os.lstat(os.path.join(folder, name)).st_mode
        if name in SKIPPED or not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
            left_out.append(name)
    return left_out


def refusal(kept):
    """Why a folder is not one that the eval kept, or None.

    The path comes from a file that anyone can write, and the folder gets its
    permissions changed and its code run: only the shape the tool makes passes.
    """
    roots = ["/tmp", "/private/tmp", os.environ.get("TMPDIR")]
    if os.path.realpath(str(kept.parent)) not in {os.path.realpath(r) for r in roots if r}:
        return "not directly under the temporary folder"
    if not kept.name.startswith("e-"):
        return "not named e-..."
    # The temporary folder is shared: another user may have put this one there.
    # First, because their folder may be closed to us.
    if os.lstat(str(kept)).st_uid != os.getuid():
        return "belongs to another user"
    for folder in (kept, kept / "out", kept / "config", kept / "sealed"):
        if folder.is_symlink() or not folder.is_dir():
            return "{} is not a plain folder".format(folder.name)
    return None


def workspace_of(kept):
    """The workspace inside a kept folder, which the eval leaves closed."""
    for folder in (kept, kept / "sealed"):
        os.chmod(str(folder), 0o700)
    workspace = kept / "sealed" / "home" / "cwd"
    inside = os.path.realpath(str(kept)) + os.sep
    if not os.path.realpath(str(workspace)).startswith(inside) or not workspace.is_dir():
        raise OSError("no workspace in the kept folder")
    return workspace


def count_tests(hidden):
    """How many tests a suite holds, for a run that never reports them."""
    return sum(
        len(re.findall(r"(?m)^\s+def test_", path.read_text(encoding="utf-8")))
        for path in hidden.glob("test_*.py")
    )


def judge(kept, hidden):
    """(passed, total, hung) of the hidden tests on a copy of a workspace.

    `hung` says why the tests never finished: that is the work's failure, so
    none of them passed. An OSError, a loaded machine that cannot start them
    for instance, is left to the caller: nothing was judged.
    """
    workspace = workspace_of(kept)
    root = pathlib.Path(tempfile.mkdtemp(prefix="compare-"))
    try:
        shutil.copytree(str(workspace), str(root / "work"), ignore=plain_files)
        shutil.copytree(str(hidden), str(root / "hidden"), ignore=plain_files)
        (root / "home").mkdir()
        report = root / "report.json"
        environment = {
            "PATH": os.environ.get("PATH", os.defpath),
            "HOME": str(root / "home"),
            "TMPDIR": str(root / "home"),
            "LANG": "en_US.UTF-8",
            "PYTHONDONTWRITEBYTECODE": "1",
            "SHOP_UNDER_TEST": str(root / "work"),
        }
        errors = root / "errors.txt"
        with open(str(errors), "wb") as stderr:
            try:
                done = subprocess.run(
                    [sys.executable, "-I", "-c", RUNNER, str(root / "hidden"), str(report)],
                    cwd=str(root),
                    env=environment,
                    stdout=subprocess.DEVNULL,
                    stderr=stderr,
                    timeout=SUITE_TIMEOUT,
                )
            except subprocess.TimeoutExpired:
                return 0, count_tests(hidden), "hidden tests timed out"
        try:
            found = json.loads(report.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            said = errors.read_text(encoding="utf-8", errors="replace").strip().splitlines()
            why = "exit {}, {}".format(done.returncode, said[-1] if said else "nothing said")
            return 0, count_tests(hidden), "hidden tests did not finish ({})".format(why)
        return found["passed"], found["total"], None
    finally:
        shutil.rmtree(str(root), ignore_errors=True)


def measure(kept):
    """(share of the session in the cost, number of agents), or (None, None)."""
    config = kept / "config"
    transcripts = sorted(config.glob("projects/*/*.jsonl"))
    if not transcripts:
        return None, None
    done = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "measure.py"), "--json"]
        + ["{}:whole".format(path) for path in transcripts],
        env=dict(os.environ, CLAUDE_CONFIG_DIR=str(config)),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if done.returncode:
        print(done.stderr.decode("utf-8", "replace").strip(), file=sys.stderr)
        return None, None
    measures = json.loads(done.stdout.decode("utf-8"))["measures"]
    session = sum(item["session_total"]["cost"] for item in measures)
    total = sum(item["total"]["cost"] for item in measures)
    agents = sum(item["agents"] for item in measures)
    # A model without a price would make the share wrong: better none.
    if not total or any(item["partial"] for item in measures):
        return None, agents
    return session / total, agents


def skill_called(trace):
    """Whether the run used the skill: a "with" run that did not tests nothing."""
    try:
        with open(str(trace), encoding="utf-8", errors="replace") as lines:
            for line in lines:
                try:
                    row = json.loads(line)
                    blocks = row["message"]["content"]
                    for block in blocks:
                        if block.get("name") == "Skill" and "aiguillage" in json.dumps(block["input"]):
                            return True
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
    except OSError:
        return None
    return False


def judge_run(case, arm, number, run):
    entry = {
        "case": case,
        "arm": arm,
        "run": number,
        # The run or its judging failed: left out of the means.
        "error": run.get("error") or ("aborted" if run.get("aborted") else None),
        # The hidden tests never finished: in the means, with nothing passed.
        "hung": None,
        "cost": run.get("costUsd"),
        "minutes": (run.get("durationSeconds") or 0) / 60,
        "passed": None,
        "total": None,
        "share": None,
        "agents": None,
        "skill": None,
    }

    def unjudged(why):
        entry["error"] = entry["error"] or why
        return entry

    trace = run.get("tracePath")
    if not trace:
        return unjudged("no kept folder")
    kept = pathlib.Path(trace).parent.parent
    try:
        if not os.path.lexists(str(kept)):
            return unjudged("kept folder gone")
        reason = refusal(kept)
        if reason:
            return unjudged("folder refused, {}: {}".format(reason, kept))
    except OSError as error:
        return unjudged("cannot judge: {}".format(error))
    try:
        entry["passed"], entry["total"], entry["hung"] = judge(kept, CASES / case / "hidden")
    except OSError as error:
        unjudged("cannot judge: {}".format(error))
    try:
        entry["share"], entry["agents"] = measure(kept)
    except (OSError, ValueError, KeyError) as error:
        print("compare: cannot measure {}: {}".format(kept, error), file=sys.stderr)
    entry["skill"] = skill_called(trace)
    return entry


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(" --- " for _ in header) + "|"]
    out += ["| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |" for row in rows]
    return "\n".join(out)


def shown(value, pattern):
    return "?" if value is None else pattern.format(value)


def problem(entry):
    return entry["error"] or entry["hung"]


def succeeded(entry):
    return not problem(entry) and entry["total"] and entry["passed"] == entry["total"]


def mean(values):
    known = [value for value in values if value is not None]
    return sum(known) / len(known) if known else None


def report(entries):
    rows = []
    for e in entries:
        tests = "{}/{}".format(e["passed"], e["total"]) if e["total"] else "?"
        status = "ok"
        if problem(e):
            status = "ERROR: " + " ".join(str(problem(e)).split())[:100]
        rows.append(
            [
                e["case"],
                e["arm"],
                e["run"],
                status,
                tests,
                shown(e["cost"], "${:.2f}"),
                shown(e["share"], "{:.0%}"),
                shown(e["agents"], "{}"),
                shown(e["minutes"], "{:.1f}"),
                {True: "yes", False: "no", None: "?"}[e["skill"]],
            ]
        )
    header = ["Case", "Skill arm", "Run", "Status", "Hidden tests", "Cost",
              "Session share", "Agents", "Minutes", "Skill called"]
    print(table(header, rows))

    rows = []
    for arm in ARMS:
        of_arm = [e for e in entries if e["arm"] == arm]
        clean = [e for e in of_arm if not e["error"]]
        rows.append(
            [
                arm,
                len(of_arm),
                sum(1 for e in of_arm if problem(e)),
                "{}/{}".format(sum(1 for e in of_arm if succeeded(e)), len(of_arm)),
                shown(mean(e["passed"] / e["total"] if e["total"] else 0 for e in of_arm), "{:.0%}"),
                shown(mean(e["cost"] for e in clean), "${:.2f}"),
                shown(mean(e["share"] for e in clean), "{:.0%}"),
                shown(mean(e["agents"] for e in clean), "{:.1f}"),
                shown(mean(e["minutes"] for e in clean), "{:.1f}"),
            ]
        )
    print("\n## Mean per arm\n")
    print(
        table(
            ["Skill arm", "Runs", "Errors", "All tests passed", "Tests passed",
             "Cost", "Session share", "Agents", "Minutes"],
            rows,
        )
    )
    print(
        "\n\"Tests passed\" counts every run, and a run that could not be judged for "
        "none passed. The other means leave out the runs that ended in error, not "
        "those whose hidden tests never finished."
    )

    counts = {}
    for e in entries:
        key = (e["case"], e["arm"])
        counts[key] = counts.get(key, 0) + (0 if problem(e) else 1)
    cases = sorted({case for case, _ in counts})
    for case in cases:
        sides = [counts.get((case, arm), 0) for arm in ARMS]
        print("{}: {} clean run(s) with the skill, {} without.".format(case, *sides))
    if any(counts.get((case, "with"), 0) != counts.get((case, "without"), 0) for case in cases):
        print("The two arms do not rest on the same runs: do not compare their means.")
    if any(e["skill"] is False and e["arm"] == "with" and not e["error"] for e in entries):
        print("Some runs of the `with` arm never called the skill: they do not measure it.")
    if any(number <= 1 for number in counts.values()):
        print("One run per side proves nothing: runs of a same task differ widely. Use --runs 3 or more.")


def main():
    parser = argparse.ArgumentParser(
        description="Compares a task led with the skill and without it."
    )
    parser.add_argument("--runs", type=int, default=1, help="runs per case and per arm (default: 1)")
    parser.add_argument("--max-cost", type=float, default=15, help="ceiling in USD (default: 15)")
    parser.add_argument("--model", default="opus", help="model of the session (default: opus)")
    parser.add_argument("--case", help="only this case")
    parser.add_argument("--jobs", type=int, default=2, help="runs at once (default: 2)")
    parser.add_argument(
        "--from", dest="source", metavar="RESULT.json",
        help="judge the runs of an earlier result again, without paying for them",
    )
    options = parser.parse_args()

    known = sorted(path.parent.name for path in CASES.glob("*/hidden"))
    if options.case and options.case not in known:
        fail("unknown case {!r}; the cases are {}".format(options.case, ", ".join(known)))
    source = pathlib.Path(options.source) if options.source else run_eval(options)
    try:
        result = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        fail("cannot read {}: {}".format(source, error))

    entries = []
    for case in result.get("cases", []):
        name = case.get("name")
        if name not in known or (options.case and name != options.case):
            continue
        for arm in ARMS:
            for number, run in enumerate(case.get("arms", {}).get(arm) or [], 1):
                print("Judging {} {} {}".format(name, arm, number), file=sys.stderr)
                entries.append(judge_run(name, arm, number, run))
    judged = {(e["case"], e["arm"]) for e in entries}
    missing = [
        "{} ({} the skill)".format(name, arm)
        for name in ([options.case] if options.case else known)
        for arm in ARMS
        if (name, arm) not in judged
    ]
    if not entries:
        fail("no run of a comparison case in {}; missing: {}".format(source, ", ".join(missing)))
    print("Result file: {}\n".format(source))
    report(entries)
    if result.get("partial"):
        print(
            "\nPARTIAL: the eval stopped early ({}), some runs are missing.".format(
                result.get("partialReason")
            )
        )
    # An earlier result may have been asked for one case only: absent is not missing.
    if missing and options.source:
        print("\nNot in this result: {}.".format(", ".join(missing)))
        missing = []
    if missing:
        print("\nMISSING: no run of {}.".format(", ".join(missing)))
    if result.get("partial") or missing or any(problem(e) for e in entries):
        sys.exit(1)


if __name__ == "__main__":
    main()
