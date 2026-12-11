#!/usr/bin/env python3
"""Compare an agent skill directory or previous release with the files in a ZIP or tar.gz archive."""
import argparse
from collections import deque
from dataclasses import dataclass
from hashlib import sha256
from html import escape
import gzip
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import string
import sys
import tarfile
from tempfile import NamedTemporaryFile, TemporaryFile, TemporaryDirectory
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile


MAX_FILE = 32 * 1024 * 1024
MAX_TOTAL = 128 * 1024 * 1024
MAX_FILES = 10000
STATES = ("missing", "changed", "extra", "matched")
LINK = re.compile(r"!?\[(?:\\.|[^\]\\])*\]\(\s*(?:<([^>\n]+)>|((?:\\.|[^()\s]|\([^()\s]*\))+))"
                  r"(?:\s+[\"'][^\"'\n]*[\"'])?\s*\)")


@dataclass(frozen=True)
class File:
    digest: str
    markdown: str = ""


def bounded_record(stream, name, size, total):
    if size > MAX_FILE or total + size > MAX_TOTAL:
        raise ValueError("input exceeds the 32 MiB file or 128 MiB total limit")
    digest = sha256()
    text = bytearray()
    seen = 0
    while True:
        chunk = stream.read(65536)
        if not chunk:
            break
        seen += len(chunk)
        if seen > size:
            raise ValueError(f"size changed while reading {name!r}")
        digest.update(chunk)
        if name.lower().endswith(".md"):
            text.extend(chunk)
    if seen != size:
        raise ValueError(f"incomplete file {name!r}")
    return File(digest.hexdigest(), text.decode("utf-8", errors="replace"))


def read_source(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("source must be a skill directory")
    files, total = {}, 0
    def on_error(error):
        raise error
    for directory, folders, names in os.walk(root, onerror=on_error):
        folders[:] = sorted(n for n in folders if n != ".git")
        for name in folders:
            if (Path(directory) / name).is_symlink():
                raise ValueError(f"source contains a directory symlink: {name!r}")
        for name in sorted(names):
            if name == ".git":
                continue
            path = Path(directory) / name
            info = path.lstat()
            rel = path.relative_to(root).as_posix()
            if not stat.S_ISREG(info.st_mode):
                raise ValueError(f"expected a regular source file: {rel!r}")
            if len(files) >= MAX_FILES:
                raise ValueError("too many source files")
            with path.open("rb") as stream:
                files[rel] = bounded_record(stream, rel, info.st_size, total)
            total += info.st_size
    if "SKILL.md" not in files:
        raise ValueError("source directory must contain SKILL.md")
    return files


def clean_path(name):
    if not name or "\\" in name or any(s in ("", ".", "..") for s in name.split("/")) or re.match(r"^[A-Za-z]:", name):
        raise ValueError(f"unsupported archive path: {name!r}")
    return name


def archive_prefix(files, seen, source_name, root, root_option="--root"):
    prefix = ""
    if root is not None:
        if root != ".":
            prefix = clean_path(root.rstrip("/")) + "/"
        if prefix and not any(n.startswith(prefix) for n in seen):
            raise ValueError(f"archive root not found: {root!r}. "
                             + root_selection_hint(files, root_option))
        if root_option == "--root" and prefix + "SKILL.md" not in files and any(
            name.startswith(prefix) and name.endswith("/SKILL.md") for name in files
        ):
            raise ValueError(f"release root {root!r} contains nested skill folders. "
                             + root_selection_hint(files, root_option))
    elif "SKILL.md" not in files and files:
        top = {n.split("/")[0] for n in files}
        if len(top) == 1:
            folder = next(iter(top))
            if all("/" in n for n in files) and (folder + "/SKILL.md" in files or folder == source_name):
                prefix = folder + "/"
        if not prefix:
            if any(n.endswith("/SKILL.md") for n in files):
                raise ValueError(root_selection_hint(files, root_option))
    if root_option == "--source-root" and prefix + "SKILL.md" not in files:
        label = prefix.rstrip("/") or "."
        raise ValueError(f"source archive root {label!r} must contain SKILL.md. "
                         + root_selection_hint(files, root_option))
    return prefix


def root_selection_hint(files, root_option):
    candidates = sorted(n.removesuffix("/SKILL.md") for n in files if n.endswith("/SKILL.md"))
    if "SKILL.md" in files:
        candidates.insert(0, ".")
    if not candidates:
        return f"Check the folder passed to {root_option}."
    shown = 30
    listing = "\n".join(f"  {candidate!r}" for candidate in candidates[:shown])
    if len(candidates) > shown:
        listing += f"\n  … {len(candidates) - shown} more"
    return (f"select a skill within the archive with {root_option} FOLDER. "
            f"Candidate folders ({len(candidates)}):\n{listing}")


def read_tar_gz(path, source_name, root, root_option="--root"):
    # Bound the uncompressed container, including metadata and padding.
    limit = MAX_TOTAL + 16 * 1024 * 1024
    with TemporaryFile() as raw:
        with gzip.open(path, "rb") as compressed:
            while True:
                block = compressed.read(65536)
                if not block:
                    break
                if raw.tell() + len(block) > limit:
                    raise ValueError("uncompressed tar exceeds the container limit")
                raw.write(block)
        raw.seek(0)
        with tarfile.open(fileobj=raw, mode="r:") as archive:
            files, seen, dirs = {}, set(), set()
            selected = clean_path(root.rstrip("/")) + "/" if root not in (None, ".") else ""
            for index, member in enumerate(archive):
                if index >= MAX_FILES:
                    raise ValueError("too many tar entries")
                path_name = member.name.removeprefix("./").rstrip("/")
                if path_name in ("", ".") and member.isdir():
                    continue
                name = clean_path(path_name)
                if name in seen:
                    raise ValueError(f"duplicate tar path: {name!r}")
                seen.add(name)
                dirs.update(str(p) for p in PurePosixPath(name).parents)
                if member.isdir():
                    dirs.add(name)
                elif member.type in (tarfile.REGTYPE, tarfile.AREGTYPE) and not member.sparse:
                    files[name] = member
                elif name.startswith(selected):
                    raise ValueError(f"unsupported tar entry: {name!r}")
            if files.keys() & dirs:
                raise ValueError("tar uses the same path as a file and a directory")
            prefix = archive_prefix(files, seen, source_name, root, root_option)
            result, total = {}, 0
            for name, member in files.items():
                if name.startswith(prefix):
                    relative = name[len(prefix):]
                    with archive.extractfile(member) as stream:
                        result[relative] = bounded_record(stream, relative, member.size, total)
                    total += member.size
            return result, prefix or "/"


def read_archive(path, source_name, root=None, *, root_option="--root"):
    with path.open("rb") as stream:
        if stream.read(2) == b"\x1f\x8b":
            return read_tar_gz(path, source_name, root, root_option)
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_FILES:
            raise ValueError("too many ZIP entries")
        files, seen, directories = {}, set(), set()
        for entry in entries:
            name = clean_path(entry.filename.removesuffix("/"))
            if name in seen:
                raise ValueError(f"duplicate ZIP path: {name!r}")
            seen.add(name)
            kind = stat.S_IFMT(entry.external_attr >> 16)
            if kind not in (0, stat.S_IFREG, stat.S_IFDIR) or entry.flag_bits & 1:
                raise ValueError(f"unsupported or encrypted ZIP entry: {name!r}")
            if entry.is_dir() or kind == stat.S_IFDIR:
                directories.add(name)
            else:
                files[name] = entry
            directories.update(str(d) for d in PurePosixPath(name).parents)
        if files.keys() & directories:
            raise ValueError("ZIP uses the same path as a file and a directory")
        prefix = archive_prefix(files, seen, source_name, root, root_option)
        result, total = {}, 0
        for name, entry in sorted(files.items()):
            if name.startswith(prefix):
                rel = name[len(prefix):]
                with archive.open(entry) as stream:
                    result[rel] = bounded_record(stream, rel, entry.file_size, total)
                total += entry.file_size
        return result, prefix or "/"


CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)\1(?!`)")
MARKDOWN_ESCAPE = re.compile(r"\\([" + re.escape(string.punctuation) + "])")


def targets(line, name, files):
    """Read inline links and exact filenames in code spans, without interpreting commands."""
    directory = posixpath.dirname(name)
    for match in CODE.finditer(line):
        literal = match.group(2).strip()
        relative = posixpath.normpath(posixpath.join(directory, literal))
        if not literal.startswith("/") and relative in files:
            yield relative
        elif literal in files:
            yield literal
    for match in LINK.finditer(CODE.sub("", line)):
        dest = MARKDOWN_ESCAPE.sub(r"\1", match.group(1) or match.group(2))
        try:
            url = urlsplit(dest)
        except ValueError:
            continue
        if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
            continue
        relative = posixpath.normpath(posixpath.join(directory, unquote(url.path)))
        if relative in files:
            yield relative


def link_routes(files):
    """Find a shortest chain of recognized file references from SKILL.md."""
    routes = {"SKILL.md": []}
    pending = deque(["SKILL.md"])
    while pending:
        name = pending.popleft()
        fence = None
        for number, line in enumerate(files[name].markdown.splitlines(), 1):
            fence_match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
            if fence_match:
                mark, rest = fence_match.groups()
                if fence is None:
                    fence = mark
                    continue
                if mark[0] == fence[0] and len(mark) >= len(fence) and not rest.strip():
                    fence = None
                    continue
            if fence:
                continue
            for target in targets(line, name, files):
                if target not in routes:
                    routes[target] = routes[name] + [(name, number)]
                    if files[target].markdown:
                        pending.append(target)
    return routes


def compare(source, archive):
    routes = link_routes(source)
    rows = []
    for name in sorted(source.keys() | archive.keys()):
        a, b = source.get(name), archive.get(name)
        if a is None:
            state = "extra"
        elif b is None:
            state = "missing"
        else:
            state = "matched" if a.digest == b.digest else "changed"
        rows.append((name, state, a.digest if a else "", b.digest if b else "", routes.get(name, [])))
    return rows


def render(rows, root, label="", *, demo=False):
    body = []
    counts = {s: sum(r[1] == s for r in rows) for s in STATES}
    for name, state, before, after, route in sorted(rows, key=lambda r: (STATES.index(r[1]), r[0])):
        details = "".join(f"<li>{escape(src)} · line {line}</li>" for src, line in route)
        reference = f"<p>Linked from the instructions</p><ol>{details}<li>{escape(name)}</li></ol>" if route else ""
        hashes = "".join(f"<dt>{label}</dt><dd>{escape(value)}</dd>" for label, value in
                         (("Source SHA-256", before), ("Archive SHA-256", after)) if value)
        body.append(f'<details data-state="{state}" data-linked="{int(bool(route) or name == "SKILL.md")}"><summary><b class="{state}">{state}</b><code>{escape(name)}</code></summary>'
                    f'{reference}<dl>{hashes}</dl></details>')
    buttons = "".join(f'<button type="button" data-filter="{s}" aria-pressed="false">{s.title()} <strong>{counts[s]}</strong></button>' for s in STATES)
    template = (Path(__file__).resolve().parent / "report.html").read_text(encoding="utf-8")
    title = label or ("Did the whole skill make it into the ZIP?" if demo else "Skill archive comparison")
    description = (f"{counts['matched']} matched, {counts['missing']} missing, "
                   f"{counts['changed']} changed, {counts['extra']} extra.")
    template = template.replace("<!--TITLE-->", escape(title)).replace("<!--DESCRIPTION-->", description)
    demo_image = ('<meta property="og:image" content="https://abelo9996.github.io/skill-unbox/preview.png">\n'
                  '<meta property="og:image:alt" content="The packing slip traces the missing handoff template through two instruction files and gives both line numbers.">\n'
                  '<meta name="twitter:card" content="summary_large_image">')
    template = template.replace("<!--PREVIEW-->", demo_image if demo else '<meta name="twitter:card" content="summary">')
    template = template.replace("<!--LABEL-->", f"<h2>{escape(label)}</h2>" if label else "")
    return template.replace("<!--COUNTS-->", buttons).replace("<!--ROOT-->", escape(root)).replace("<!--FILES-->", "".join(body))


SUPABASE_REVISION = "544bfc56c89afe2b87b20017a59b2c6e9502a1fb"
SUPABASE_SKILL = "supabase-postgres-best-practices"
SUPABASE_RELEASE = "https://github.com/supabase/agent-skills/releases/download/v0.1.9/"


def download_example(url, expected_digest, destination):
    request = Request(url, headers={"User-Agent": "skill-unbox release example"})
    with urlopen(request, timeout=25) as response:
        data = response.read(4 * 1024 * 1024 + 1)
    if len(data) > 4 * 1024 * 1024 or sha256(data).hexdigest() != expected_digest:
        raise ValueError(f"download did not match the recorded release bytes: {url}")
    destination.write_bytes(data)


def compare_inputs(source_path, release_path, source_root=None, release_root=None):
    if source_path.is_file() and not source_path.is_symlink():
        source, prefix = read_archive(source_path, None, source_root, root_option="--source-root")
        source_name = PurePosixPath(prefix).name
    else:
        if source_root is not None:
            raise ValueError("--source-root requires a source archive")
        source = read_source(source_path)
        source_name = source_path.resolve().name
    release, prefix = read_archive(release_path, source_name, release_root)
    return source, release, prefix


def supabase_example():
    with TemporaryDirectory() as folder:
        source_path, release_path = Path(folder) / "source.tar.gz", Path(folder) / "release.tar.gz"
        download_example(f"https://codeload.github.com/supabase/agent-skills/tar.gz/{SUPABASE_REVISION}",
                         "aa2aff26eddf7df67d9d94edb253a933ac9ad91b130ee8e9be60fe4736f371d9", source_path)
        download_example(SUPABASE_RELEASE + SUPABASE_SKILL + ".tar.gz",
                         "b7fc538bc4319134b295f2e8c01f9b1ccca7e63e4666f11b81de8b7f944cf187", release_path)
        root = f"agent-skills-{SUPABASE_REVISION}/skills/{SUPABASE_SKILL}"
        return compare_inputs(source_path, release_path, source_root=root)


def terminal_path(path):
    # Keep a filename on one comparison row even if it contains control characters.
    return path if path.isprintable() else repr(path)


def main(argv=None):
    # Windows pipes can use a legacy code page. Preserve unrepresentable paths
    # as escapes instead of failing while printing an otherwise valid report.
    if argv is None:
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", help="skill directory or baseline release archive")
    parser.add_argument("archive", type=Path, nargs="?")
    parser.add_argument("--root", help="select the skill folder in the release archive")
    parser.add_argument("--source-root", help="select the skill folder in the baseline archive")
    samples = parser.add_mutually_exclusive_group()
    samples.add_argument("--supabase", action="store_true", help="download and verify the pinned Supabase Postgres skill release")
    samples.add_argument("--demo", action="store_true", help="compare the bundled example")
    parser.add_argument("--html", type=Path, help="write an interactive standalone report")
    parser.add_argument("--label", default="", help="give the HTML comparison a title, such as a release tag")
    gates = parser.add_mutually_exclusive_group()
    gates.add_argument("--check", action="store_true", help="exit 1 for any file difference")
    gates.add_argument("--check-linked", action="store_true", help="exit 1 for changes to SKILL.md or files reachable by a recognized reference")
    args = parser.parse_args(argv)
    if args.source_root is not None and (args.demo or args.supabase):
        parser.error("--source-root is for a user-supplied archive")
    if args.demo:
        if args.source or args.archive:
            parser.error("use --demo by itself or supply both paths")
        example = Path(__file__).resolve().parent / "examples"
        args.source, args.archive = example / "field-notes", example / "incomplete.skill"
    if args.supabase and (args.source or args.archive or args.root):
        parser.error("--supabase selects its own source, release and root")
    if not args.supabase and (not args.source or not args.archive):
        parser.error("provide SOURCE and ARCHIVE or choose an example")
    try:
        if args.supabase:
            source, archive, root = supabase_example()
            args.label = args.label or "Supabase Postgres Best Practices · v0.1.9"
        else:
            source, archive, root = compare_inputs(args.source, args.archive, args.source_root, args.root)
        rows = compare(source, archive)
        if args.html:
            dest = args.html.resolve()
            if args.source and (dest == args.archive.resolve() or dest == args.source.resolve() or args.source.resolve() in dest.parents):
                raise ValueError("write the report outside the source folder and archive")
            with NamedTemporaryFile("w", encoding="utf-8", dir=dest.parent, delete=False) as temp:
                pending = Path(temp.name)
                try:
                    temp.write(render(rows, root, args.label, demo=args.demo))
                    temp.close()
                    os.replace(pending, dest)
                finally:
                    pending.unlink(missing_ok=True)
        for state in STATES:
            print(f"{state:8} {sum(row[1] == state for row in rows)}")
        for name, state, _, _, route in rows:
            if state != "matched":
                trail = " → ".join(
                    [f"{terminal_path(p)}:{n}" for p, n in route] + [terminal_path(name)]
                )
                print(f"{state:8} {trail}")
        if args.check_linked:
            blockers = [name for name, state, _, _, route in rows
                        if state != "matched" and (route or name == "SKILL.md")]
            if blockers:
                print("Linked check failed for:", file=sys.stderr)
                for name in blockers:
                    print(f"  {terminal_path(name)}", file=sys.stderr)
                print("Include the listed source files in the package or update their references, "
                      "rebuild the archive, and run --check-linked again.", file=sys.stderr)
            return int(bool(blockers))
        if args.check and any(row[1] != "matched" for row in rows):
            print("Compare each listed path with the intended source, rebuild the release, "
                  "and run --check again.", file=sys.stderr)
            return 1
        return 0
    except (OSError, ValueError, BadZipFile, tarfile.TarError, RuntimeError, EOFError) as exc:
        print(f"skill-unbox: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
