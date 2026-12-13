"""Tests for asd-ste100/scripts/ste_dictionary.py.

Run from the repo root: python -m unittest discover -s tests

Every word and meaning in the fixtures is invented. Do not add text from ASD-STE100.
The script is run as a subprocess, so no __pycache__ folder ends up in the skill folder.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "asd-ste100"
SCRIPT = SKILL / "scripts" / "ste_dictionary.py"
BUILT_IN = SKILL / "references" / "microsoft-word-list.jsonl"

HEADER = {"standard": "ASD-STE100", "issue": "0"}
ENTRIES = [
    {"word": "BLORP", "pos": "v", "status": "approved", "meaning": "To make a thing round",
     "forms": ["BLORPS", "BLORPED"], "page": "X-1"},
    {"word": "blorp", "pos": "n", "status": "not_approved", "alternatives": ["ROUNDNESS (n)"]},
    {"word": "frindle", "pos": "v", "status": "not_approved",
     "alternatives": ["BLORP (v)", "ZANT (v)"]},
    {"word": "ZANT", "pos": "v", "status": "approved", "meaning": "To put a thing in a box"},
    {"word": "in zant of", "pos": "prep", "status": "not_approved", "alternatives": ["NEAR-BOX (prep)"]},
]

SUGGESTIONS = [
    {"standard": "Example tips", "issue": "1", "kind": "suggestions"},
    {"word": "frindle", "guidance": "Don't use as a verb.", "alternatives": ["zant"],
     "forms": ["frindled"], "page": "https://example.com/frindle"},
    {"word": "b.q.", "guidance": "Don't use.", "alternatives": ["blorp quib"]},
    {"word": "snood/wug", "guidance": "Don't use."},
]


class SteDictionaryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.dictionary = self.home / "dictionary.jsonl"
        self.write_dictionary([HEADER] + ENTRIES)

    def write_dictionary(self, records):
        lines = [r if isinstance(r, str) else json.dumps(r) for r in records]
        self.dictionary.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def run_cli(self, *args, dictionary=True):
        command = [sys.executable, str(SCRIPT), *args]
        if dictionary:
            command += ["--dictionary", str(self.dictionary)]
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        return subprocess.run(command, capture_output=True, encoding="utf-8", env=env)

    def check_text(self, text, *args):
        document = self.home / "document.md"
        document.write_text(text, encoding="utf-8")
        return self.run_cli("check", str(document), *args)

    # lookup

    def test_lookup_approved_word_shows_status_part_of_speech_meaning_and_page(self):
        result = self.run_cli("lookup", "zant")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ZANT (v): approved. To put a thing in a box", result.stdout)

    def test_lookup_unapproved_word_shows_alternatives(self):
        result = self.run_cli("lookup", "frindle")
        self.assertIn("frindle (v): not approved. Alternatives: BLORP (v); ZANT (v)", result.stdout)

    def test_lookup_returns_every_entry_for_a_word(self):
        result = self.run_cli("lookup", "Blorp")
        self.assertIn("BLORP (v): approved", result.stdout)
        self.assertIn("[page X-1]", result.stdout)
        self.assertIn("blorp (n): not approved", result.stdout)

    def test_lookup_matches_a_listed_form(self):
        self.assertIn("BLORP (v): approved", self.run_cli("lookup", "blorped").stdout)

    def test_lookup_does_not_guess_unlisted_forms(self):
        result = self.run_cli("lookup", "zanting")
        self.assertIn("zanting: not listed", result.stdout)
        self.assertIn("technical name or technical verb", result.stdout)
        self.assertNotIn("not approved", result.stdout)

    def test_lookup_matches_a_phrase(self):
        self.assertIn("in zant of (prep): not approved", self.run_cli("lookup", "in zant of").stdout)

    def test_output_names_the_issue(self):
        self.assertIn("Issue 0", self.run_cli("lookup", "zant").stdout)
        self.assertIn("Issue 0", self.check_text("Zant it.").stdout)

    # required issue

    def test_different_required_issue_is_flagged_as_not_authoritative(self):
        result = self.run_cli("lookup", "zant", "--issue", "7")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not authoritative", result.stdout)

    def test_matching_required_issue_is_not_flagged(self):
        self.assertNotIn("not authoritative", self.run_cli("lookup", "zant", "--issue", "0").stdout)

    # check

    def test_check_groups_words_and_gives_line_numbers(self):
        result = self.check_text("Frindle the gizmo.\nZant it.\nThen frindle.\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        unapproved, unlisted = result.stdout.split("Not listed")
        self.assertIn("frindle (lines 1, 3)", unapproved)
        self.assertIn("gizmo (line 1)", unlisted)
        self.assertNotIn("zant (line", result.stdout)

    def test_check_separates_words_whose_status_depends_on_use(self):
        result = self.check_text("Blorp the disc.")
        self.assertIn("Depends on part of speech or meaning", result.stdout)
        self.assertIn("blorp (line 1)", result.stdout)

    def test_check_finds_phrases_but_not_across_sentences(self):
        self.assertIn("in zant of (line 1)", self.check_text("Put it in zant\nof the lid.").stdout)
        self.assertNotIn("in zant of", self.check_text("Put it in. Zant of the lid.").stdout)

    def test_check_ignores_code(self):
        result = self.check_text("Zant `frindle` now.\n\n```\nfrindle --gizmo\n```\n\nLast frindle.\n")
        self.assertIn("frindle (line 7)", result.stdout)
        self.assertNotIn("gizmo", result.stdout)

    def test_check_does_not_claim_compliance(self):
        self.assertIn("does not show compliance", self.check_text("Zant.").stdout)

    # the dictionary is optional

    def test_no_dictionary_uses_the_built_in_list_and_is_not_an_error(self):
        document = self.home / "document.md"
        document.write_text("Utilize the zant.", encoding="utf-8")
        for args in (("lookup", "utilize"), ("check", str(document))):
            with self.subTest(args=args):
                result = self.run_cli(*args, dictionary=False)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stderr, "")
                self.assertIn("optional", result.stdout)
                self.assertIn("Microsoft Writing Style Guide", result.stdout)
                self.assertIn("not ASD-STE100", result.stdout)
                self.assertIn("Alternatives: use", result.stdout)

    def test_user_dictionary_replaces_the_built_in_list(self):
        result = self.check_text("Utilize the zant.")
        self.assertNotIn("Microsoft", result.stdout)
        self.assertIn("utilize (line 1)", result.stdout.split("Not listed")[1])

    def test_built_in_list_is_not_used_if_the_dictionary_is_damaged(self):
        self.assert_rejected([HEADER, "{not json"], "line 2")

    def test_default_location_is_used(self):
        folder = self.home / ".asd-ste100"
        folder.mkdir()
        self.dictionary.rename(folder / "dictionary.jsonl")
        self.assertIn("ZANT (v): approved", self.run_cli("lookup", "zant", dictionary=False).stdout)

    # suggestion lists

    def test_suggestions_show_guidance_alternatives_and_source(self):
        self.write_dictionary(SUGGESTIONS)
        result = self.run_cli("lookup", "frindled")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("frindle: Don't use as a verb. Alternatives: zant. [https://example.com/frindle]",
                      result.stdout)

    def test_suggestions_are_never_presented_as_approval_status(self):
        self.write_dictionary(SUGGESTIONS)
        for result in (self.check_text("Frindle the gizmo."), self.run_cli("lookup", "frindle", "gizmo")):
            self.assertIn("not ASD-STE100", result.stdout)
            self.assertNotIn("approved", result.stdout.lower())

    def test_suggestions_check_does_not_list_the_other_words(self):
        self.write_dictionary(SUGGESTIONS)
        result = self.check_text("Frindle the gizmo.")
        self.assertIn("frindle (line 1)", result.stdout)
        self.assertNotIn("gizmo", result.stdout)

    def test_suggestions_say_so_if_nothing_matches(self):
        self.write_dictionary(SUGGESTIONS)
        self.assertIn("No suggestions", self.check_text("Open the gizmo.").stdout)

    def test_suggestions_ignore_a_required_issue_but_say_so(self):
        self.write_dictionary(SUGGESTIONS)
        result = self.run_cli("lookup", "frindle", "--issue", "9")
        self.assertIn("Issue 9 was not checked", result.stdout)

    def test_check_finds_abbreviations_and_slash_terms(self):
        self.write_dictionary(SUGGESTIONS)
        result = self.check_text("Open it (b.q., now).\nGet a snood/wug.\n")
        self.assertIn("b.q. (line 1)", result.stdout)
        self.assertIn("snood/wug (line 2)", result.stdout)

    def test_suggestion_without_guidance_is_rejected(self):
        self.assert_rejected([SUGGESTIONS[0], {"word": "wug"}], "line 2", "guidance")

    def test_unknown_kind_is_rejected(self):
        self.assert_rejected([dict(HEADER, kind="quib"), ENTRIES[3]], "kind")

    # the built-in list

    def test_built_in_list_has_attribution_and_no_repeated_words(self):
        records = [json.loads(line) for line in BUILT_IN.read_text(encoding="utf-8").splitlines()]
        header, entries = records[0], records[1:]
        self.assertEqual(header["kind"], "suggestions")
        for text in ("Microsoft", "CC BY 4.0", "creativecommons.org/licenses/by/4.0", "Changes:",
                     "github.com/MicrosoftDocs/microsoft-style-guide"):
            self.assertIn(text, header["notice"])
        words = [word.lower() for entry in entries for word in [entry["word"], *entry.get("forms", [])]]
        self.assertEqual(len(words), len(set(words)))
        for entry in entries:
            self.assertTrue(entry["page"].startswith("https://learn.microsoft.com/style-guide/"), entry)

    def test_every_built_in_term_is_found_in_text(self):
        words = [word for line in BUILT_IN.read_text(encoding="utf-8").splitlines()[1:]
                 for entry in [json.loads(line)] for word in [entry["word"], *entry.get("forms", [])]]
        document = self.home / "document.md"
        document.write_text("".join(f"Xyzzy {word}, xyzzy\n" for word in words), encoding="utf-8")
        output = self.run_cli("check", str(document), dictionary=False).stdout.lower()
        missing = [word for word in words if f"- {word.lower()} (line" not in output]
        self.assertEqual(missing, [])

    # bad dictionary files are rejected, never partly used

    def assert_rejected(self, records, *messages):
        self.write_dictionary(records)
        result = self.run_cli("lookup", "zant")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)
        for message in messages:
            self.assertIn(message, result.stderr)

    def test_missing_header_is_rejected(self):
        self.assert_rejected(ENTRIES, "line 1")

    def test_empty_file_is_rejected(self):
        self.assert_rejected([""], "header")

    def test_header_without_entries_is_rejected(self):
        self.assert_rejected([HEADER], "no entries")

    def test_every_bad_line_is_reported(self):
        self.assert_rejected(
            [HEADER, ENTRIES[3], "{not json", {"word": "quib", "pos": "n", "status": "maybe"},
             {"word": "snood", "status": "approved", "meaning": "A hat"}, [],
             {"word": "QUIB", "pos": "n", "status": "approved"},
             {"word": "wug", "pos": "n", "status": "not_approved", "alternatives": "ZANT (v)"}],
            "line 3", "line 4", "status", "line 5", "pos", "line 6", "line 7", "meaning",
            "line 8", "alternatives")

    def test_missing_document_is_reported_without_a_traceback(self):
        result = self.run_cli("check", str(self.home / "nothing.md"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("nothing.md", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_file_saved_with_a_byte_order_mark_is_accepted(self):
        self.dictionary.write_text(self.dictionary.read_text(encoding="utf-8"), encoding="utf-8-sig")
        self.assertEqual(self.run_cli("lookup", "zant").returncode, 0)


if __name__ == "__main__":
    unittest.main()
