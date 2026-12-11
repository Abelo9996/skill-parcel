from contextlib import redirect_stdout, redirect_stderr
from io import BytesIO, StringIO
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from zipfile import ZipFile

from skill_unbox import File, compare, link_routes, main, read_archive, read_source, render


class ParcelTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "notes"
        self.source.mkdir()
        (self.source / "SKILL.md").write_text("# Notes\n\n[guide](guide.md)\n")
        (self.source / "guide.md").write_text("[form](form.txt)\n")
        (self.source / "form.txt").write_text("A\n")
        self.archive = self.root / "release.skill"

    def pack(self, files):
        with ZipFile(self.archive, "w") as zipfile:
            for path, data in files.items():
                zipfile.writestr(path, data)

    def cli(self, *flags):
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return main([str(self.source), str(self.archive), *flags])

    def test_wrapped_archive_and_nested_missing_link(self):
        self.pack({"notes/SKILL.md": (self.source / "SKILL.md").read_bytes(), "notes/guide.md": b"old", "notes/<draft>.txt": b"x"})
        actual, prefix = read_archive(self.archive, "notes")
        rows = compare(read_source(self.source), actual)
        self.assertEqual(prefix, "notes/")
        result = {r[0]: r for r in rows}
        self.assertEqual(result["form.txt"][1], "missing")
        self.assertEqual(result["form.txt"][4], [("SKILL.md", 3), ("guide.md", 1)])
        self.assertEqual(result["guide.md"][1], "changed")
        self.assertEqual(result["<draft>.txt"][1], "extra")
        self.assertIn("&lt;draft&gt;", render(rows, prefix))
        stdout = StringIO()
        stderr = StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main([str(self.source), str(self.archive), "--check"])
        self.assertEqual(result, 1)
        self.assertIn("form.txt", stdout.getvalue())
        self.assertIn("rebuild the release, and run --check again", stderr.getvalue())

    def test_share_preview_describes_this_report(self):
        from html.parser import HTMLParser

        class Preview(HTMLParser):
            def __init__(self):
                super().__init__()
                self.meta = {}

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag == "meta" and "property" in attrs:
                    self.meta[attrs["property"]] = attrs["content"]

        rows = [("SKILL.md", "matched", "abc", "abc", [])]
        preview = Preview()
        preview.feed(render(rows, "notes/", 'Notes "A&B"'))
        self.assertEqual(preview.meta["og:title"], 'Notes "A&B" · skill-unbox')
        self.assertEqual(preview.meta["og:description"], "1 matched, 0 missing, 0 changed, 0 extra.")
        self.assertNotIn("og:image", preview.meta)
        demo = Preview()
        demo.feed(render(rows, "field-notes/", demo=True))
        self.assertTrue(demo.meta["og:image"].endswith("/preview.png"))

    def test_complete_and_empty_archives(self):
        self.pack({p.name: p.read_bytes() for p in self.source.iterdir()})
        self.assertEqual(self.cli("--check"), 0)
        self.pack({})
        self.assertEqual(self.cli("--check"), 1)
        self.assertEqual(self.cli(), 0)
        self.assertEqual([r[1] for r in compare(read_source(self.source), {})], ["missing"] * 3)

    def test_multi_skill_root_must_be_explicit(self):
        self.pack({"a/SKILL.md": "one", "b/SKILL.md": "two"})
        self.assertEqual(self.cli(), 2)
        selected, prefix = read_archive(self.archive, "notes", "b")
        self.assertEqual(prefix, "b/")
        self.assertEqual(selected["SKILL.md"].markdown, "two")
        self.assertEqual(self.cli("--root", "unknown"), 2)

    def test_path_errors_and_source_preservation(self):
        self.pack({"../escape": b"x"})
        self.assertEqual(self.cli(), 2)
        self.pack({"x": "file", "x/y": "nested"})
        self.assertEqual(self.cli(), 2)
        self.pack({})
        self.assertEqual(self.cli("--html", str(self.source / "SKILL.md")), 2)
        self.assertEqual(self.cli("--html", str(self.archive)), 2)
        self.archive.write_bytes(b"invalid zip")
        self.assertEqual(self.cli(), 2)

    def test_markdown_cycles_and_fenced_examples(self):
        files = {"SKILL.md": File("", "```md\n[hidden](a)\n```\n[real](<file%20name.md>)"),
                 "file name.md": File("", "[again](SKILL.md)"), "a": File("")}
        self.assertEqual(link_routes(files), {"SKILL.md": [], "file name.md": [("SKILL.md", 4)]})

    def test_linked_gate_recognizes_escaped_punctuation_in_markdown(self):
        (self.source / "SKILL.md").write_text(r"[steps](setup\(macOS\).md)")
        (self.source / "setup(macOS).md").write_text("Setup")
        self.pack({p.name: p.read_bytes() for p in self.source.iterdir() if p.name != "setup(macOS).md"})
        self.assertEqual(self.cli("--check-linked"), 1)
        self.assertEqual(link_routes(read_source(self.source))["setup(macOS).md"], [("SKILL.md", 1)])

    def test_linked_gate_and_literal_paths(self):
        (self.source / "SKILL.md").write_text("Use `guide.md`. Ignore `python x.py`.")
        (self.source / "notes.txt").write_text("Internal development notes")
        self.pack({p.name: p.read_bytes() for p in self.source.iterdir() if p.name != "notes.txt"})
        self.assertEqual(self.cli("--check"), 1)
        self.assertEqual(self.cli("--check-linked"), 0)
        self.pack({"SKILL.md": (self.source / "SKILL.md").read_bytes()})
        self.assertEqual(self.cli("--check-linked"), 1)
        mapped = link_routes(read_source(self.source))
        self.assertEqual(mapped["form.txt"], [("SKILL.md", 1), ("guide.md", 1)])

    def test_release_pair_uses_baseline_links_and_independent_roots(self):
        baseline = self.root / "before.skill"
        with ZipFile(baseline, "w") as bundle:
            bundle.writestr("old/notes/SKILL.md", "[guide](guide.md)")
            bundle.writestr("old/notes/guide.md", "old copy")
            bundle.writestr("other/SKILL.md", "unrelated")
        release = self.root / "after.tar.gz"
        with tarfile.open(release, "w:gz") as bundle:
            for name in ("new/notes/SKILL.md", "other/SKILL.md"):
                content = b"[guide](guide.md)"
                info = tarfile.TarInfo(name)
                info.size = len(content)
                bundle.addfile(info, BytesIO(content))
        args = [str(baseline), str(release), "--root", "new/notes", "--check-linked"]
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as err:
            self.assertEqual(main(args), 2)
            self.assertIn("--source-root FOLDER. Candidate folders (2):\n  'old/notes'\n  'other'", err.getvalue())
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as err:
            self.assertEqual(main([str(baseline), str(release), "--source-root", "old/notes"]), 2)
            self.assertIn("--root FOLDER. Candidate folders (2):\n  'new/notes'\n  'other'", err.getvalue())
        with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()):
            self.assertEqual(main(args + ["--source-root", "old/notes"]), 1)
            self.assertIn("SKILL.md:1 → guide.md", out.getvalue())
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(main([str(release), str(release), "--source-root", "new/notes",
                                   "--root", "new/notes", "--check"]), 0)

    def test_explicit_archive_root_dot_uses_the_top_level_skill(self):
        baseline = self.root / "before.zip"
        with ZipFile(baseline, "w") as bundle:
            bundle.writestr("SKILL.md", "top level")
            bundle.writestr("docs/index.md", "documentation only")
            bundle.writestr("skills/notes/SKILL.md", "nested")
        self.pack({"SKILL.md": "top level", "docs/index.md": "documentation only",
                   "skills/notes/SKILL.md": "nested"})
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as err:
            self.assertEqual(main([str(baseline), str(self.archive), "--source-root", "docs"]), 2)
            self.assertIn("Candidate folders (2):\n  '.'\n  'skills/notes'", err.getvalue())
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(main([str(baseline), str(self.archive), "--source-root", ".",
                                   "--root", ".", "--check"]), 0)

    def test_source_archive_requires_an_entry_point_and_is_preserved(self):
        baseline = self.root / "before.zip"
        with ZipFile(baseline, "w") as bundle:
            bundle.writestr("notes.txt", "notes only")
            bundle.writestr("docs/index.md", "documentation only")
            bundle.writestr("skills/notes/SKILL.md", "ok")
        self.pack({"SKILL.md": "ok"})
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as err:
            self.assertEqual(main([str(baseline), str(self.archive), "--source-root", "docs"]), 2)
            self.assertIn("source archive root 'docs' must contain SKILL.md", err.getvalue())
            self.assertIn("--source-root FOLDER. Candidate folders (1):\n  'skills/notes'", err.getvalue())
        with ZipFile(baseline, "w") as bundle:
            bundle.writestr("SKILL.md", "ok")
        before = baseline.read_bytes()
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(main([str(baseline), str(self.archive), "--html", str(baseline)]), 2)
        self.assertEqual(before, baseline.read_bytes())


    def test_boundaries_in_archive_filenames_stay_on_one_terminal_row(self):
        self.pack({"unexpected\nmatched 99.txt": "text"})
        stdout = StringIO()
        with redirect_stdout(stdout), redirect_stderr(StringIO()):
            result = main([str(self.source), str(self.archive), "--check"])
        self.assertEqual(result, 1)
        self.assertIn(r"unexpected\nmatched 99.txt", stdout.getvalue())
        self.assertNotIn("\nmatched 99.txt", stdout.getvalue())
