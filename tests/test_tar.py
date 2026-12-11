import io
from pathlib import Path
import tarfile
import tempfile
import unittest

from skill_unbox import read_archive


class ReleaseTarTest(unittest.TestCase):
    def test_wrapped_regular_files_and_rejected_links(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "release.tar.gz"
            with tarfile.open(path, "w:gz") as out:
                info = tarfile.TarInfo("./demo/SKILL.md")
                info.size = 4
                out.addfile(info, io.BytesIO(b"demo"))
            files, prefix = read_archive(path, "demo")
            self.assertEqual(prefix, "demo/")
            self.assertEqual(files["SKILL.md"].markdown, "demo")
            with tarfile.open(path, "w:gz") as out:
                info = tarfile.TarInfo("link")
                info.type = tarfile.SYMTYPE
                info.linkname = "elsewhere"
                out.addfile(info)
            with self.assertRaisesRegex(ValueError, "unsupported tar entry"):
                read_archive(path, "demo")

    def test_mistyped_nested_root_lists_choices_for_that_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "baseline.tar.gz"
            with tarfile.open(path, "w:gz") as out:
                for name in ("skills/notes", "skills/search"):
                    info = tarfile.TarInfo(f"{name}/SKILL.md")
                    info.size = 4
                    out.addfile(info, io.BytesIO(b"demo"))
            with self.assertRaisesRegex(
                ValueError, r"(?s)archive root not found: 'skills/note'.*--source-root FOLDER"
                r".*'skills/notes'.*'skills/search'"
            ):
                read_archive(path, None, "skills/note", root_option="--source-root")
            with self.assertRaisesRegex(
                ValueError, r"(?s)release root 'skills' contains nested skill folders.*--root"
                r".*'skills/notes'.*'skills/search'"
            ):
                read_archive(path, None, "skills")
            files, prefix = read_archive(path, None, "skills/notes", root_option="--source-root")
            self.assertEqual((list(files), prefix), (["SKILL.md"], "skills/notes/"))


    def test_explicit_archive_top_level_for_source_and_release(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "release.tar.gz"
            with tarfile.open(path, "w:gz") as out:
                info = tarfile.TarInfo("SKILL.md")
                info.size = 4
                out.addfile(info, io.BytesIO(b"demo"))
            for option in ("--root", "--source-root"):
                with self.subTest(option=option):
                    files, prefix = read_archive(path, None, ".", root_option=option)
                    self.assertEqual((list(files), prefix), (["SKILL.md"], "/"))
