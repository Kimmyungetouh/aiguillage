#!/usr/bin/env python3
"""Checks measure.py on a made-up transcript.

Run it from anywhere: python3 scripts/test_measure.py
"""

import contextlib
import importlib.util
import io
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("measure", HERE / "measure.py")
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)

TABLE = """# Routing

| Step | low | medium | high | What for |
|---|---|---|---|---|
| Plan | sonnet high | opus high | fable high | Split |
| Tests: running | haiku medium | haiku medium | haiku medium | Run |

## Price benchmarks

| Model | Price | Ratio |
|---|---|---|
| haiku | $1 / $5 | 1 |
| opus | $10 / $50 | 10 |
"""

FRENCH_TABLE = """| Étape | low | medium | high | Pour quoi |
|---|---|---|---|---|
| Tests : exécution | haiku medium | haiku medium | haiku medium | Lancer |

| Modèle | Prix | Rapport |
|---|---|---|
| haiku | 0,10 $ / 0,50 $ | 1 |
"""

# The current format: a column for cache reads, and a second price for the
# long prompts of one model.
TIERED_TABLE = """| Model | Input / output | Cache read | Ratio to haiku |
|---|---|---|---|
| haiku | $1 / $5 | $0.10 | 1 |
| haiku, prompt over 100,000 tokens | $5 / $25 | $0.25 | 5 |
| sonnet | $2 / $10 | $0.10 | 2 |
| opus | $4 / $20 | $0.20 | 4 |
"""


def answer(identifier, model, usage, stamp, content=None, effort="high"):
    return {
        "type": "assistant",
        "timestamp": stamp,
        "effort": effort,
        "message": {"id": identifier, "model": model, "usage": usage, "content": content or []},
    }


def skill_call(stamp):
    return {"type": "user", "timestamp": stamp, "invokedSkill": {"name": "aiguillage"}}


class MeasureTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        root = pathlib.Path(self.folder.name)
        self.table = root / "routing.md"
        self.table.write_text(TABLE, encoding="utf-8")
        self.french = root / "repartition.md"
        self.french.write_text(FRENCH_TABLE, encoding="utf-8")

        launch = [{"type": "tool_use", "name": "Agent", "id": "toolu_1", "input": {}}]
        first = {
            "input_tokens": 1000,
            "output_tokens": 200,
            "cache_read_input_tokens": 5000,
            "cache_creation_input_tokens": 500,
            "cache_creation": {"ephemeral_5m_input_tokens": 400, "ephemeral_1h_input_tokens": 100},
        }
        only_in_iterations = {
            "input_tokens": 0,
            "output_tokens": 0,
            "iterations": [{"input_tokens": 10, "output_tokens": 20}],
        }
        rows = [
            answer("m0", "claude-opus-5-5", {"input_tokens": 100, "output_tokens": 10}, "2026-01-01T09:00:00.000Z"),
            skill_call("2026-01-01T10:00:00.000Z"),
            # One answer, stored as two rows that repeat its usage.
            answer("m1", "claude-opus-5-5", first, "2026-01-01T10:00:05.000Z"),
            answer("m1", "claude-opus-5-5", first, "2026-01-01T10:00:06.000Z", launch),
            answer("m2", "claude-opus-5-5", only_in_iterations, "2026-01-01T10:01:00.000Z"),
            {"type": "system", "subtype": "turn_duration", "durationMs": 30000},
            skill_call("2026-01-01T11:00:00.000Z"),
            answer("m3", "claude-opus-5-5", {"input_tokens": 7, "output_tokens": 3}, "2026-01-01T11:00:05.000Z"),
        ]
        self.session = root / "projects" / "-tmp-demo" / "0123abcd.jsonl"
        self.session.parent.mkdir(parents=True)
        lines = [json.dumps(row) for row in rows] + ['{"type": "assistant", "cut sho']
        self.session.write_text("\n".join(lines) + "\n", encoding="utf-8")

        agents = self.session.with_suffix("") / "subagents"
        agents.mkdir(parents=True)
        spent = {"input_tokens": 50, "output_tokens": 40}
        agent_rows = [
            answer("a1", "claude-haiku-5-5", spent, "2026-01-01T10:00:10.000Z"),
            answer("a2", "claude-haiku-5-5", spent, "2026-01-01T10:00:40.000Z"),
            # Taken up again an hour later: the wait is not time at work.
            answer("a3", "claude-haiku-5-5", spent, "2026-01-01T11:00:40.000Z"),
        ]
        (agents / "agent-x.jsonl").write_text(
            "\n".join(json.dumps(row) for row in agent_rows) + "\n", encoding="utf-8"
        )
        (agents / "agent-x.meta.json").write_text(
            json.dumps({"toolUseId": "toolu_1", "description": "Tests: running: unit suite", "effort": "medium"}),
            encoding="utf-8",
        )

        self.prices, _ = measure.read_prices([self.table])
        self.steps = measure.read_steps([self.table])

    def tearDown(self):
        self.folder.cleanup()

    def run_of(self, number):
        session = measure.Session(self.session)
        window = session.windows()[number - 1]
        return measure.measure(session, "test", *window, self.prices, self.steps, measure.CACHE_RATES)

    def test_tables(self):
        self.assertEqual(self.prices, {"haiku": (1.0, 5.0), "opus": (10.0, 50.0)})
        self.assertEqual(set(self.steps), {"Plan", "Tests: running"})
        french, _ = measure.read_prices([self.french])
        self.assertEqual(french, {"haiku": (0.1, 0.5)})

    def test_steps_are_read_from_the_description(self):
        step_of = measure.step_of
        self.assertEqual(step_of("Tests: running: unit suite", self.steps), ("Tests: running", "unit suite"))
        self.assertEqual(step_of("tests : running the suite", self.steps), ("Tests: running", "the suite"))
        self.assertEqual(step_of("Look for the code", self.steps), ("", "Look for the code"))
        french = measure.read_steps([self.french])
        self.assertEqual(step_of("Tests: exécution, suite", french), ("Tests : exécution", "suite"))

    def test_a_run_counts_each_answer_once(self):
        result = self.run_of(1)
        tokens = result["session_total"]["tokens"]
        self.assertEqual(tokens["input"], 1010)
        self.assertEqual(tokens["output"], 220)
        self.assertEqual(tokens["cache read"], 5000)
        self.assertEqual(tokens["cache write 5m"], 400)
        self.assertEqual(tokens["cache write 1h"], 100)
        self.assertEqual(result["session_total"]["calls"], 2)
        # (1010 + 400 x 1.25 + 100 x 2 + 5000 x 0.1) x $10 + 220 x $50, per million.
        self.assertAlmostEqual(result["session_total"]["cost"], 0.0331)
        self.assertEqual(result["session_seconds"], 30)

    def test_an_agent_belongs_to_the_run_that_started_it(self):
        first, second = self.run_of(1), self.run_of(2)
        self.assertEqual(first["agents"], 1)
        self.assertEqual(second["agents"], 0)
        agent = [line for line in first["lines"] if line["agent"]][0]
        self.assertEqual(agent["step"], "Tests: running")
        self.assertEqual(agent["what"], "unit suite")
        self.assertEqual(agent["model"], "haiku")
        self.assertEqual(agent["effort"], "medium")
        self.assertEqual(agent["tokens"]["output"], 120)
        self.assertAlmostEqual(agent["cost"], (150 * 1 + 120 * 5) / 1_000_000)
        self.assertEqual(agent["seconds"], 30)
        self.assertEqual(second["total"]["tokens"]["input"], 7)

    def test_the_whole_session(self):
        session = measure.Session(self.session)
        result = measure.measure(
            session, "test", 0, float("inf"), None, self.prices, self.steps, measure.CACHE_RATES, True
        )
        self.assertEqual(result["session_total"]["tokens"]["input"], 1117)
        self.assertEqual(result["agents"], 1)

    def test_a_model_without_a_price(self):
        result = measure.line("Session", "", [("claude-unknown-1", "", [1, 0, 0, 0, 1])], self.prices, measure.CACHE_RATES)
        self.assertIsNone(result["cost"])
        self.assertTrue(result["partial"])

    def tiered(self):
        file = pathlib.Path(self.folder.name) / "tiered.md"
        file.write_text(TIERED_TABLE, encoding="utf-8")
        return file

    def cost(self, model, tokens, prices, rates=measure.CACHE_RATES):
        return measure.line("Session", "", [(model, "", tokens)], prices, rates)["cost"]

    def test_each_model_has_its_cache_read_price(self):
        prices, _ = measure.read_prices([self.tiered()])
        read = [0, 0, 0, 10_000, 0]
        for model, per_million in (("haiku", 0.10), ("sonnet", 0.10), ("opus", 0.20)):
            self.assertAlmostEqual(self.cost(model, read, prices), 10_000 * per_million / 1_000_000)

    def test_a_table_without_cache_read_column_counts_a_tenth_of_the_input(self):
        # The column of one table does not carry over to the next one.
        file = pathlib.Path(self.folder.name) / "old.md"
        file.write_text(
            "| Setting | Cache read |\n|---|---|\n| x | $9 |\n\n" + TABLE, encoding="utf-8"
        )
        prices, _ = measure.read_prices([file])
        self.assertAlmostEqual(self.cost("opus", [0, 0, 0, 10_000, 0], prices), 10_000 * 1.0 / 1_000_000)

    def test_a_long_prompt_is_paid_at_the_second_price(self):
        prices, _ = measure.read_prices([self.tiered()])
        # The prompt is input + written + read: exactly 100,000, then one more.
        short = [40_000, 10_000, 10_000, 40_000, 1_000]
        long = [40_001, 10_000, 10_000, 40_000, 1_000]
        below = (40_000 * 1 + 10_000 * 1.25 + 10_000 * 2) * 1 + 40_000 * 0.10 + 1_000 * 5
        above = (40_001 * 1 + 10_000 * 1.25 + 10_000 * 2) * 5 + 40_000 * 0.25 + 1_000 * 25
        self.assertAlmostEqual(self.cost("claude-haiku-5-5", short, prices), below / 1_000_000)
        self.assertAlmostEqual(self.cost("claude-haiku-5-5", long, prices), above / 1_000_000)
        # Call by call: two short prompts do not add up to a long one.
        calls = [("haiku", "", short), ("haiku", "", short), ("haiku", "", long)]
        total = measure.line("Session", "", calls, prices, measure.CACHE_RATES)["cost"]
        self.assertAlmostEqual(total, (2 * below + above) / 1_000_000)

    def printed(self, *arguments, table=None):
        argv = ["measure.py", str(self.session), "--prices", str(table or self.tiered()), *arguments]
        output = io.StringIO()
        with mock.patch("sys.argv", argv), contextlib.redirect_stdout(output):
            measure.main()
        return output.getvalue()

    def test_cache_rates_replace_the_prices_of_the_table(self):
        prices, _ = measure.read_prices([self.tiered()])
        tokens = [0, 1_000, 1_000, 200_000, 0]
        # On the second tier too: (1000 x 3 + 1000 x 4 + 200000 x 0.5) x $5.
        self.assertAlmostEqual(self.cost("haiku", tokens, prices, (3.0, 4.0, 0.5)), 0.535)

        given = json.loads(self.printed("--json", "--cache-rates", "1.25,2,0.5"))
        self.assertEqual(given["cache_rates"], [1.25, 2.0, 0.5])
        self.assertIn("read at 0.5 times the input price.", self.printed("--cache-rates", "1.25,2,0.5"))

        default = json.loads(self.printed("--json"))
        self.assertEqual(default["cache_rates"], [1.25, 2.0, None])
        self.assertIn("read at the price of the table.", self.printed())

    def test_the_report_says_when_a_table_gives_no_cache_price(self):
        self.assertIn(
            "read at 0.1 times the input price: this table gives no cache price.",
            self.printed(table=self.table),
        )

    def test_the_order_of_the_tables(self):
        root = pathlib.Path(self.folder.name)
        repository, config = root / "repository", root / "config"
        given = root / "given.md"
        in_repository = repository / "skills" / "aiguillage" / "routing" / "claude-code.md"
        installed = config / "skills" / "aiguillage" / "routing" / "claude-code.md"
        old = config / "skills" / "aiguillage" / "routing.md"
        expected = [given, in_repository, installed, old]
        for number, file in enumerate(expected, 1):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(TABLE.replace("$1 / $5", f"${number} / $5"), encoding="utf-8")

        with mock.patch.object(measure, "HERE", repository / "scripts"), mock.patch.dict(
            os.environ, {"CLAUDE_CONFIG_DIR": str(config)}
        ):
            # A file given by hand is the only one to look at.
            self.assertEqual(measure.table_files(str(given)), [given])
            self.assertEqual(measure.table_files(None), expected[1:])
            for number, file in enumerate(expected[1:], 2):
                prices, used = measure.read_prices(measure.table_files(None))
                self.assertEqual((prices["haiku"][0], used), (number, file))
                file.write_text("no price here\n", encoding="utf-8")


    def test_a_given_table_without_prices_stops_the_script(self):
        root = pathlib.Path(self.folder.name)
        empty = root / "empty.md"
        empty.write_text("no price here\n", encoding="utf-8")
        for given in (root / "mistyped.md", empty):
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors), self.assertRaises(SystemExit) as stop:
                self.printed(table=given)
            self.assertEqual(stop.exception.code, 1)
            self.assertIn(str(given), errors.getvalue())

    def test_each_iteration_of_an_answer_has_its_own_prompt(self):
        prices, _ = measure.read_prices([self.tiered()])

        def priced(*sizes, top=0):
            iterations = [{"input_tokens": size, "output_tokens": 1_000} for size in sizes]
            usage = {"input_tokens": top, "iterations": iterations}
            file = pathlib.Path(self.folder.name) / "iterations.jsonl"
            row = answer("i1", "claude-haiku-5-5", usage, "2026-01-01T09:00:00.000Z")
            file.write_text(json.dumps(row) + "\n", encoding="utf-8")
            calls = [(model, effort, used) for _, model, effort, used in measure.Transcript(file).calls]
            return measure.line("Session", "", calls, prices, measure.CACHE_RATES)

        result = priced(60_000, 60_000)
        self.assertEqual((result["calls"], result["tokens"]["input"]), (1, 120_000))
        self.assertAlmostEqual(result["cost"], (120_000 * 1 + 2_000 * 5) / 1_000_000)
        mixed = priced(60_000, 110_000)
        self.assertAlmostEqual(mixed["cost"], (60_000 * 1 + 1_000 * 5 + 110_000 * 5 + 1_000 * 25) / 1_000_000)
        # What the figures above hold beyond the iterations is still paid.
        more = priced(60_000, 60_000, top=130_000)
        self.assertEqual(more["tokens"]["input"], 130_000)
        self.assertAlmostEqual(more["cost"], (130_000 * 1 + 2_000 * 5) / 1_000_000)

if __name__ == "__main__":
    unittest.main()
