# skill-unbox

Agent skill diff for release authors. Compare ZIP and tar.gz files with their source or a prior release. Inspect 36 matching files from Supabase.

<a href="https://abelo9996.github.io/skill-unbox/supabase-postgres.html">
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/supabase-preview.png">
  <img src="docs/walkthrough.gif" alt="Filter the Supabase release and compare matching SHA-256 fingerprints" width="880">
</picture>
</a>

```sh
uvx --from git+https://github.com/Abelo9996/skill-unbox skill-unbox --supabase --check
```

All 36 files in Supabase’s v0.1.9 Postgres skill matched their tagged source. [Reproduce the result](examples/supabase.md).

[Watch the walkthrough](https://abelo9996.github.io/skill-unbox/watch.html) · [Explore the interactive report](https://abelo9996.github.io/skill-unbox/supabase-postgres.html)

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

## Limits

File hashes establish byte equality. The tool reads regular files and follows supported Markdown references. It never runs the skill. [Exit codes, reference rules and archive limits](docs/reading-results.md).

## Reproduce and contribute

Run `python3 examples/build.py` to rebuild both sample archives and `python3 -m unittest discover -s tests -v` to check the comparison. A useful issue includes a tiny skill folder, a reproducible archive, and the file status or reference chain you expected. [Share another release comparison](examples/story-skills.md) with a source revision, archive digest and selected root.

[See a release that omits a referenced file](examples/release-check.md) · [Evidence](docs/EVIDENCE.md) · [Impact](docs/IMPACT.md)
