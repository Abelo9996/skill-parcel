# skill-unbox

Agent skill diff for release authors. See which files shipped, changed, or went missing in a ZIP or tar.gz. Try it on 36 files from Supabase. Runs locally.

[![Supabase’s Postgres skill release, with all 36 tagged source files matched byte for byte.](docs/supabase-preview.png)](https://abelo9996.github.io/skill-unbox/supabase-postgres.html)

```sh
uvx --from git+https://github.com/Abelo9996/skill-unbox skill-unbox --supabase --check
```

All 36 files in Supabase’s v0.1.9 Postgres skill matched their tagged source. [Reproduce the result](examples/supabase.md).

The command uses uv and Git to install the CLI, then downloads two pinned public archives. Your own files are compared locally. The [interactive report](https://abelo9996.github.io/skill-unbox/supabase-postgres.html) opens without installation.

The CLI supports Linux, macOS and Windows.

## Compare your own skill

```sh
uvx --from git+https://github.com/Abelo9996/skill-unbox skill-unbox path/to/my-skill release.skill --html report.html --check-linked
```

A source folder must contain `SKILL.md`. Supply a ZIP, ZIP-format `.skill`, or gzip-compressed tar archive. A single enclosing skill folder is recognized automatically. For a bundle containing several skills, select one with `--root skills/my-skill`. [Try the Premise Workshop comparison](examples/story-skills.md) to verify one of the 24 skills in a published Story Skills bundle. Put the report outside the source directory and keep private reports local if their file names are sensitive.

To compare two published releases without checking out the source, pass the older archive first:

```sh
skill-unbox previous.skill current.tar.gz --check-linked
```

Both archives may be ZIP or tar.gz. For multi-skill bundles, select the earlier folder with `--source-root` and the later one with `--root`. Missing and changed files are measured against the earlier release. [Reproduce the comparison using two Supabase archives](examples/supabase.md).

The comparison reads regular files, including binary assets and dotfiles. Only the source tree’s `.git` metadata is skipped. Every file participates in the comparison, including intentionally excluded files. Link breadcrumbs follow local inline Markdown links, images, and exact filenames in backticks from `SKILL.md`. Code spans resolve beside the current document first, then at the skill root. Script imports and dynamically constructed paths are outside that check. File hashes establish byte equality. The tool reads the archive in place and runs no bundled code.

## Limits

Normal comparisons exit 0. With `--check`, differences exit 1. Use `--check-linked` to gate only on `SKILL.md` and files reached through these references. This lets packaging exclude unrelated development files. Input errors exit 2. Inputs are limited to 32 MiB per file, 128 MiB per side and 10,000 entries. A tar container can occupy up to 144 MiB uncompressed including headers and padding. Symlinks and encrypted archives are unsupported.

## Reproduce and contribute

Run `python3 examples/build.py` to rebuild both sample archives and `python3 -m unittest discover -s tests -v` to check the comparison. A useful issue includes a tiny skill folder, a reproducible archive, and the file status or reference chain you expected. [Share another release comparison](examples/story-skills.md) with a source revision, archive digest and selected root.

[See a release that omits a referenced file](examples/release-check.md) · [Evidence](docs/EVIDENCE.md) · [Impact](docs/IMPACT.md)
