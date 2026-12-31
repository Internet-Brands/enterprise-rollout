"""Regression checks for replies saved across several lines; synthetic data only."""
import json
from pathlib import Path
import tempfile
import unittest

import analyze

OPUS = "claude-opus-5-5"
FULL = {"input_tokens": 2, "output_tokens": 175,
        "cache_creation_input_tokens": 465, "cache_read_input_tokens": 161557}
TEXT = {"type": "text", "text": "Checking."}
THINKING = {"type": "thinking", "thinking": ""}


def tool(tid, name="Bash", **inp):
    return {"type": "tool_use", "id": tid, "name": name, "input": inp or {"command": "ls"}}


def line(mid, block, usage=FULL, cwd="/work/project", ts="2026-12-04T16:48:08Z"):
    message = {"model": OPUS, "content": [block], "usage": usage}
    if mid:
        message["id"] = mid
    return {"type": "assistant", "timestamp": ts, "cwd": cwd, "message": message}


def result(tid):
    return {"type": "user", "timestamp": "2026-12-04T16:48:09Z", "message": {
        "content": [{"type": "tool_result", "tool_use_id": tid, "content": "ok"}]}}


class ReplyUsageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, entries, name="s.jsonl"):
        path = self.root / name
        path.write_text("\n".join(json.dumps(e) for e in entries))
        return str(path)

    def analyze(self, entries):
        return analyze.analyze_files([self.write(entries)])

    def test_split_reply_counts_usage_cost_and_turn_once(self):
        s = self.analyze([line("m1", THINKING), line("m1", TEXT), line("m1", tool("t1")), result("t1")])
        self.assertEqual((s.input_tokens, s.output_tokens, s.cache_creation, s.cache_read),
                         (2, 175, 465, 161557))
        self.assertEqual(s.assistant_turns, 1)
        self.assertEqual(s.models[OPUS], 1)
        self.assertAlmostEqual(s.cost_total, analyze.turn_cost(FULL, OPUS))
        repo = next(iter(s.repos.values()))
        self.assertEqual((repo["turns"], repo["output"], repo["cache_read"]), (1, 175, 161557))
        self.assertAlmostEqual(repo["cost"], s.cost_total)
        self.assertEqual(sum(s.fit_counts.values()), 1)

    def test_last_recorded_usage_wins_and_missing_usage_is_ignored(self):
        partial = dict(FULL, output_tokens=3)
        s = self.analyze([line("m1", TEXT, partial), line("m1", tool("t1")), line("m1", TEXT, None)])
        self.assertEqual(s.output_tokens, 175)

    def test_parallel_calls_keep_every_tool_and_count_as_one_batch(self):
        # Claude Code can write a result before the reply's next tool call.
        s = self.analyze([line("m1", tool("t1", "Read", file_path="/a")), result("t1"),
                          line("m1", tool("t2", "Read", file_path="/b")), result("t2")])
        self.assertEqual((s.tool_use_total, s.tool_results, s.reads), (2, 2, 2))
        self.assertEqual((s.tool_msgs, s.batched_tool_msgs), (1, 1))
        self.assertEqual(s.redundant_reads, 0)

    def test_short_opus_check_uses_the_whole_reply(self):
        short = dict(FULL, output_tokens=20)
        s = self.analyze([line("m1", TEXT, short), line("m1", tool("t1"), short),
                          line("m2", TEXT, short)])
        self.assertEqual((s.opus_turns, s.opus_simple_turns), (2, 1))

    def test_subagent_replies_count_once(self):
        path = self.write([line("m1", TEXT), line("m1", tool("t1"))], "agent.jsonl")
        s = analyze.Stats()
        analyze.fold_subagent_tokens([path], s)
        self.assertEqual((s.subagent_turns, s.subagent_output_tokens, s.cache_read), (1, 175, 161557))
        self.assertAlmostEqual(s.subagent_cost_total, analyze.turn_cost(FULL, OPUS))
        self.assertEqual(s.tool_use_total, 0)

    def test_lines_without_an_id_and_different_ids_stay_separate(self):
        s = self.analyze([line(None, TEXT), line(None, TEXT), line("m1", TEXT), line("m2", TEXT)])
        self.assertEqual((s.assistant_turns, s.output_tokens), (4, 700))

    def test_reply_end_time_still_sets_the_last_activity(self):
        s = self.analyze([line("m1", TEXT), line("m1", tool("t1"), ts="2026-12-04T16:50:00Z")])
        self.assertEqual(s.last_ts, analyze.parse_ts("2026-12-04T16:50:00Z"))


if __name__ == "__main__":
    unittest.main()
