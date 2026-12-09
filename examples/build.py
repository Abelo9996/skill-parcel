"""Rebuild both sample .skill archives using only the Python standard library."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
for complete in (False, True):
    source = HERE / "field-notes"
    files = {p.relative_to(source).as_posix(): p.read_bytes() for p in sorted(source.rglob("*")) if p.is_file()}
    if not complete:
        del files["templates/handoff.md"]
        files["references/style.md"] = b"# Style\n\nUse active voice.\n"
        files["draft.txt"] = b"Packing note left in the release.\n"
    with ZipFile(HERE / ("complete.skill" if complete else "incomplete.skill"), "w") as archive:
        for name, data in sorted(files.items()):
            archive.writestr(ZipInfo("field-notes/" + name), data)
