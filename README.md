# skill-parcel

**Did the whole skill make it into the ZIP?** Compare an agent skill’s source folder with its release archive. See which files went missing, which bytes changed, and which instructions lead to a missing file.

[Open the packing slip](https://abelo9996.github.io/skill-parcel/) · [Inspect the example skill](examples/field-notes/) · [Explore a published release](https://abelo9996.github.io/skill-parcel/skill-forge-v2.2.3.html)

[![The packing slip traces the missing handoff template through two instruction files and gives both line numbers.](docs/preview.png)](https://abelo9996.github.io/skill-parcel/)

In the example, the main instructions made it into the archive. The handoff template they point to did not. Select **Missing** in the demo, then open `templates/handoff.md` to follow the reference back to its source line.

```text
SKILL.md:8 → references/format.md:3 → templates/handoff.md
```

[Compare the release gates on two Skill Forge ZIPs](examples/release-check.md#when-the-linked-check-passes). One archive omits 26 source files and still passes the linked check. The other omits a workflow its instructions reference.

## Try it

With Python 3.9 or newer:

```sh
git clone https://github.com/Abelo9996/skill-parcel.git
cd skill-parcel
python3 skill_parcel.py --demo --html packing-slip.html
```

Open `packing-slip.html` to filter files or inspect their SHA-256 fingerprints. The example contains one missing file, one changed file, one extra file and two byte-for-byte matches. Try the complete archive to see a clean result:

```sh
python3 skill_parcel.py examples/field-notes examples/complete.skill --check
```

## Compare your own skill

```sh
python3 skill_parcel.py path/to/my-skill release.skill --html report.html --check
```

The source folder must contain `SKILL.md`. Supply a ZIP or ZIP-format `.skill` archive. A single enclosing skill folder is recognized automatically. For a bundle containing several skills, select one with `--root skills/my-skill`. [Try the Premise Workshop comparison](examples/story-skills.md) to verify one of the 24 skills in a published Story Skills bundle. Put the report outside the source directory and keep private reports local if their file names are sensitive.

The comparison reads regular files, including binary assets and dotfiles. Only the source tree’s `.git` metadata is skipped. Every file participates in the comparison, including intentionally excluded files. Link breadcrumbs follow local inline Markdown links, images, and exact filenames in backticks from `SKILL.md`. Code spans resolve beside the current document first, then at the skill root. Script imports and dynamically constructed paths are outside that check. File hashes establish byte equality. The tool reads the archive in place and runs no bundled code.

Normal comparisons exit 0. With `--check`, differences exit 1. Use `--check-linked` to gate only on `SKILL.md` and files reached through these references. This lets packaging exclude unrelated development files. Input errors exit 2. Inputs are limited to 32 MiB per file, 128 MiB per side and 10,000 entries. Symlinks and encrypted archives are unsupported.

## Reproduce and contribute

Run `python3 examples/build.py` to rebuild both sample archives and `python3 -m unittest discover -s tests -v` to check the comparison. A useful issue includes a tiny skill folder, a reproducible archive, and the file status or reference chain you expected. [Share another release comparison](examples/story-skills.md) with a source revision, archive digest and selected root.
