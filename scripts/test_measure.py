#!/usr/bin/env python3
"""Checks measure.py on a made-up transcript.

Run it from anywhere: python3 scripts/test_measure.py
"""

import importlib.util
import json
import pathlib
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()
