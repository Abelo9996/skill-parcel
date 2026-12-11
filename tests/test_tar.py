import io
from pathlib import Path
import tarfile
import tempfile
import unittest

from skill_parcel import read_archive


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
