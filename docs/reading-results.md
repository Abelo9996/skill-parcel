# Reading a release comparison

The comparison reads regular files, including binary assets and dotfiles. Only the source tree’s `.git` metadata is skipped. Every file participates in the comparison, including intentionally excluded files. Link breadcrumbs follow local inline Markdown links, images, and exact filenames in backticks from `SKILL.md`. Code spans resolve beside the current document first, then at the skill root. Script imports and dynamically constructed paths are outside that check. File hashes establish byte equality. The tool reads the archive in place and runs no bundled code.

## Exit codes and input limits

Normal comparisons exit 0. With `--check`, differences exit 1. Use `--check-linked` to gate only on `SKILL.md` and files reached through these references. This lets packaging exclude unrelated development files. Input errors exit 2. Inputs are limited to 32 MiB per file, 128 MiB per side and 10,000 entries. A tar container can occupy up to 144 MiB uncompressed including headers and padding. Symlinks and encrypted archives are unsupported.
