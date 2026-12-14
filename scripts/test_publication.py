"""Regression tests for private terms in public source and skill archives."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

import check_publication as scan
import validate


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.list = self.folder / "review.txt"
        self.list.write_text("Example Restricted\n", encoding="utf-8")
        self.terms = scan.load_terms(self.list)

    def test_case_and_unicode_forms(self):
        self.assertTrue(scan.matches("Ｅxample RESTRICTED", self.terms))
        self.assertFalse(scan.matches("ordinary financing example", self.terms))

    def test_literal_punctuation_and_matching_path(self):
        path = self.folder / "notes.md"
        path.write_text("ordinary financing example", encoding="utf-8")
        self.assertTrue(scan.contains_term(path, "Example Restricted/notes.md", self.terms))
        self.assertFalse(scan.matches("dealx123", {"deal.123"}))

    def test_archive_members_and_comments(self):
        path = self.folder / "fixture.skill"
        for name, content, comment in (("SKILL.md", "example restricted", b""),
                                       ("Example Restricted.md", "clear", b""),
                                       ("SKILL.md", "clear", b"Example Restricted")):
            with self.subTest(name=name, content=content, comment=comment):
                with ZipFile(path, "w") as archive:
                    archive.writestr(name, content)
                    archive.comment = comment
                self.assertTrue(scan.contains_term(path, path.name, self.terms))

    def test_configuration_errors(self):
        with patch.object(scan, "ROOT", self.folder):
            with self.assertRaises(ValueError):
                scan.load_terms(self.list)
        self.list.write_text("  \n", encoding="utf-8")
        with self.assertRaises(ValueError):
            scan.load_terms(self.list)

    def test_cli_counts_without_printing_terms_or_sensitive_names(self):
        checkout = self.folder / "published"
        checkout.mkdir()
        path = checkout / "Example Restricted.md"
        path.write_text("example restricted", encoding="utf-8")
        output = io.StringIO()
        with patch.object(scan, "ROOT", checkout), patch.object(scan, "source_files", return_value=[path]), \
                patch("sys.argv", ["check_publication", "--terms", str(self.list)]), \
                contextlib.redirect_stdout(output):
            self.assertEqual(scan.main(), 1)
        self.assertNotIn("restricted", output.getvalue().lower())
        self.assertIn("content: 1", output.getvalue())

    def test_cli_distinguishes_clear_files_and_an_unreadable_list(self):
        checkout = self.folder / "published"
        checkout.mkdir()
        path = checkout / "case.md"
        path.write_text("public financing example", encoding="utf-8")
        with patch.object(scan, "ROOT", checkout), patch.object(scan, "source_files", return_value=[path]):
            with patch("sys.argv", ["check_publication", "--terms", str(self.list)]), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(scan.main(), 0)
            error = io.StringIO()
            with patch("sys.argv", ["check_publication", "--terms", str(self.folder / "private-name")]), \
                    contextlib.redirect_stderr(error):
                self.assertEqual(scan.main(), 2)
            self.assertNotIn("private-name", error.getvalue())


class ArchiveSourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "skills" / "example" / "SKILL.md"
        self.source.parent.mkdir(parents=True)
        self.source.write_bytes(b"public version 1")
        self.archive = self.root / "example.skill"

    def check(self, files, comment=b""):
        with ZipFile(self.archive, "w") as archive:
            for name, value in files.items():
                info = ZipInfo(name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, value)
            archive.comment = comment
        with patch.object(validate, "ROOT", self.root):
            validate.verify_download(self.archive, "example", [self.source])

    def test_exact_source_required_even_when_size_is_identical(self):
        self.check({"example/SKILL.md": self.source.read_bytes()})
        with self.assertRaisesRegex(ValueError, "differs from source"):
            self.check({"example/SKILL.md": b"public version 2"})

    def test_reproducible_archive_and_source_only_prompts(self):
        prompts = self.source.parent / "evals" / "evals.json"
        prompts.parent.mkdir()
        prompts.write_bytes(b"[]")
        readme = self.source.parent / "README.md"
        readme.write_bytes(b"Read me")
        files = [self.source, readme, prompts]
        with patch.object(validate, "ROOT", self.root), patch.object(
                validate, "SOURCE_ONLY", {"example/evals/evals.json"}):
            built = validate.archive_bytes("example", files)
            self.assertEqual(built, validate.archive_bytes("example", list(reversed(files))))
            self.archive.write_bytes(built)
            validate.verify_download(self.archive, "example", files)
            with ZipFile(self.archive) as archive:
                self.assertEqual(archive.namelist(), ["example/README.md", "example/SKILL.md"])

    def test_unsafe_member_type_or_trailing_bytes_rejected(self):
        with patch.object(validate, "ROOT", self.root):
            with ZipFile(self.archive, "w") as archive:
                info = ZipInfo("example/SKILL.md")
                info.create_system = 3
                info.external_attr = 0o120777 << 16
                archive.writestr(info, self.source.read_bytes())
            with self.assertRaisesRegex(ValueError, "deterministic build"):
                validate.verify_download(self.archive, "example", [self.source])
            self.archive.write_bytes(validate.archive_bytes("example", [self.source]) + b"extra")
            with self.assertRaisesRegex(ValueError, "deterministic build"):
                validate.verify_download(self.archive, "example", [self.source])

    def test_rejects_unexpected_distribution_sources(self):
        with patch.object(validate, "ROOT", self.root):
            for name in (".local.txt", "review.xlsx", "SKILL.MD"):
                file = self.source.parent / name
                file.write_bytes(b"unreviewed")
                with self.subTest(name=name), self.assertRaises(ValueError):
                    validate.archive_bytes("example", [self.source, file])

    def test_missing_extra_and_commented_archives_are_rejected(self):
        expected = {"example/SKILL.md": self.source.read_bytes()}
        for files, comment in (({}, b""), ({**expected, "example/notes.txt": b"extra"}, b""),
                               (expected, b"unreviewed annotation")):
            with self.subTest(names=list(files), comment=comment):
                with self.assertRaises(ValueError):
                    self.check(files, comment)


if __name__ == "__main__":
    unittest.main()
