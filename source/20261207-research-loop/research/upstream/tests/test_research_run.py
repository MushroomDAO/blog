"""Behavioral checks for provenance and run completion boundaries."""

import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout


SPEC = importlib.util.spec_from_file_location("research_run", Path(__file__).parents[1] / "scripts" / "research_run.py")
RUN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUN)


class RunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name) / "run"
        self.base.mkdir()
        self.data = RUN.new_run("Does the evidence support the proposed mechanism?")

    def add_evidence(self):
        self.data["sources"] = [{"id": "S1", "title": "Primary source", "location": "https://example.org/study",
            "accessed_at": "2026-11-07", "access": "full", "limitations": ""}]
        self.data["claims"] = [{"id": "C1", "text": "The measured effect is positive.", "kind": "observation",
            "status": "supported", "confidence": "medium", "limits": "Only the measured sample.",
            "evidence": [{"source_id": "S1", "locator": "Table 2", "relation": "supports", "note": "The table reports the sign of the measured effect."}]}]

    def errors(self):
        return RUN.validate_run(self.data, self.base)

    def cli(self, *args):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return RUN.main(list(args))

    def test_new_record_and_question_preservation(self):
        question = "  是否成立？\nCheck $HOME literally.  "
        fresh = Path(self.temp.name) / "fresh"
        self.assertEqual(self.cli("init", str(fresh), "--question", question), 0)
        record = json.loads((fresh / "run.json").read_text())
        self.assertEqual(record["question"], question)
        self.assertEqual(RUN.validate_run(record, fresh), [])

    def test_init_never_overwrites(self):
        target = self.base / "run.json"
        target.write_text("preserve me")
        self.assertEqual(self.cli("init", str(self.base), "--question", "new question"), 1)
        self.assertEqual(target.read_text(), "preserve me")

    def test_invalid_init_does_not_create_directory(self):
        target = Path(self.temp.name) / "bad"
        self.assertEqual(self.cli("init", str(target), "--question", " "), 1)
        self.assertFalse(target.exists())

    def test_supported_requires_accessible_evidence(self):
        self.add_evidence()
        self.assertEqual(self.errors(), [])
        self.data["sources"][0]["access"] = "unavailable"
        self.assertTrue(any("unavailable" in error for error in self.errors()))
        self.data["sources"][0]["access"] = "full"
        self.data["claims"][0]["evidence"][0]["source_id"] = "invented"
        self.assertTrue(any("unknown source" in error for error in self.errors()))

    def test_partial_sources_and_inferences_need_limits(self):
        self.add_evidence()
        self.data["sources"][0]["access"] = "partial"
        self.assertTrue(self.errors())
        self.data["sources"][0]["limitations"] = "Abstract only; methods unavailable."
        self.data["claims"][0]["kind"] = "inference"
        self.data["claims"][0]["limits"] = ""
        self.assertTrue(self.errors())
        self.data["claims"][0]["limits"] = "Mechanism remains untested."
        self.assertEqual(self.errors(), [])

    def test_contested_and_refuted_require_correct_relations(self):
        self.add_evidence()
        claim = self.data["claims"][0]
        claim["status"] = "contested"
        self.assertTrue(self.errors())
        contrary = copy.deepcopy(claim["evidence"][0])
        contrary["relation"] = "contradicts"
        claim["evidence"].append(contrary)
        self.assertEqual(self.errors(), [])
        claim["status"] = "refuted"
        claim["evidence"] = [contrary]
        self.assertEqual(self.errors(), [])

    def test_completion_requires_review_and_closeout(self):
        self.add_evidence()
        self.data["status"] = "complete"
        self.assertTrue(self.errors())
        self.data["review"].update(verdict="pass", reviewer="Independent reviewer")
        self.data["closeout"] = {"answer": "The claim is supported within this sample.", "limitations": "No causal inference.",
            "next_step": "Collect independent evidence.", "reason": "The bounded review is complete."}
        self.assertEqual(self.errors(), [])
        self.data["review"]["critical_open"] = 1
        self.assertTrue(self.errors())
        self.data["review"]["critical_open"] = 0
        self.data["review"]["reviewer"] = ""
        self.assertTrue(self.errors())

    def test_unresolved_claim_can_be_reported_honestly(self):
        self.add_evidence()
        self.data["claims"][0].update(status="unresolved", evidence=[], confidence="low")
        self.assertEqual(self.errors(), [])

    def test_local_sources_exist_and_cannot_escape(self):
        self.add_evidence()
        source = self.data["sources"][0]
        source["location"] = "data.csv"
        self.assertTrue(self.errors())
        (self.base / "data.csv").write_text("value\n1\n")
        self.assertEqual(self.errors(), [])
        outside = Path(self.temp.name) / "private.csv"
        outside.write_text("secret")
        source["location"] = "../private.csv"
        self.assertTrue(self.errors())
        source["location"] = str(outside)
        self.assertTrue(self.errors())
        (self.base / "link.csv").symlink_to(outside)
        source["location"] = "link.csv"
        self.assertTrue(self.errors())

    def test_duplicate_ids_rejected(self):
        self.add_evidence()
        self.data["sources"].append(copy.deepcopy(self.data["sources"][0]))
        self.data["claims"].append(copy.deepcopy(self.data["claims"][0]))
        self.assertEqual(sum("duplicate ID" in error for error in self.errors()), 2)

    def test_budget_and_decision_bounds(self):
        self.data["budget"]["iterations_used"] = 4
        self.assertTrue(self.errors())
        self.data["budget"]["iterations_used"] = 0
        self.data["decisions"] = [{"iteration": 1, "action": "search", "rationale": "A missing source."}]
        self.assertTrue(self.errors())

    def test_malformed_types_return_errors_without_crashing(self):
        for value in (None, [], True, "bad", 1):
            with self.subTest(root=value):
                self.assertTrue(RUN.validate_run(value, self.base))
        self.add_evidence()
        cases = [("version", True), ("budget", []), ("sources", [None]), ("claims", [None]),
                 ("claims", [{"status": [], "kind": [], "evidence": [None]}]), ("decisions", [None]),
                 ("review", []), ("closeout", [])]
        for key, value in cases:
            with self.subTest(key=key, value=value):
                malformed = copy.deepcopy(self.data)
                malformed[key] = value
                self.assertTrue(RUN.validate_run(malformed, self.base))
        self.data["budget"]["iterations_used"] = True
        self.assertTrue(self.errors())

    def test_json_duplicate_properties_and_nonfinite_values_rejected(self):
        for content in ('{"version":1,"version":1}', '{"value":NaN}', '{broken'):
            with self.subTest(content=content):
                (self.base / "run.json").write_text(content)
                self.assertEqual(self.cli("check", str(self.base)), 1)

    def test_invalid_urls_rejected(self):
        self.add_evidence()
        for location in ("ftp://example.org/data", "https:///missing-host", "https://[broken"):
            with self.subTest(location=location):
                self.data["sources"][0]["location"] = location
                self.assertTrue(self.errors())


if __name__ == "__main__":
    unittest.main()
