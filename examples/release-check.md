# Compare a published skill release

[Explore the interactive release comparison](https://abelo9996.github.io/skill-parcel/skill-forge-v2.2.3.html)

Skill Forge v2.2.3 ships a ZIP built from a source tree that also contains development files. Compare the release with its tagged source to see the difference between inspecting every file and following the instructions’ references.

```sh
git clone --depth 1 --branch v2.2.3 https://github.com/zztimur/skill-forge.git source
gh release download v2.2.3 --repo zztimur/skill-forge --pattern skill-forge.zip
python3 skill_parcel.py source skill-forge.zip --html release-check.html --label "Skill Forge v2.2.3"
```

| Scope | Matched | Changed | Source only | Archive only |
| --- | ---: | ---: | ---: | ---: |
| Entire tree | 35 | 0 | 35 | 1 |
| Entry point and files reachable by recognized references | 33 | 0 | 1 | 0 |

Select **Only files reachable from SKILL.md**, then **Missing**. The remaining file is a GitHub workflow mentioned by the release-receipt guide. Run the same comparison with `--check-linked` to see the blocking path on standard error. Skill Forge’s [packager](https://github.com/zztimur/skill-forge/blob/dafa376f6bbc943358667e4a68d3020b52b7d0c8/scripts/package_skill.py) excludes `.github` from release archives. Both gates exit 1. Only `.github/workflows/capture-release-receipt.yml` blocks the linked check. Reference tracing covers inline Markdown links and literal filenames in code spans.

The source commit was `dafa376f6bbc943358667e4a68d3020b52b7d0c8`. The downloaded archive matched the release asset’s SHA-256, `2b3488e73a11508e1401de19352fed8df1f7f118e9885bab5176f2b3257bf891`. [Release assets](https://github.com/zztimur/skill-forge/releases/tag/v2.2.3) · [Source reference](https://github.com/zztimur/skill-forge/blob/dafa376f6bbc943358667e4a68d3020b52b7d0c8/references/release-receipt.md#L21)

## When the linked check passes

[Open Skill Forge v2.1.0](https://abelo9996.github.io/skill-parcel/skill-forge-v2.1.0.html) and turn on **Only files reachable from SKILL.md**. Missing drops from 26 to zero. All 26 omissions are outside the recognized reference paths. The one archive-only file also has no source reference.

| Release | Source only | Archive only | Full check | Linked check |
| --- | ---: | ---: | --- | --- |
| [v2.1.0](https://abelo9996.github.io/skill-parcel/skill-forge-v2.1.0.html) | 26 | 1 | Exit 1 | Exit 0 |
| [v2.2.3](https://abelo9996.github.io/skill-parcel/skill-forge-v2.2.3.html) | 35 | 1 | Exit 1 | Exit 1 |

To reproduce the first row, repeat the clone and download above in a clean directory with tag `v2.1.0`. Verify the [source commit](https://github.com/zztimur/skill-forge/commit/f6e5f2b0bca2087a09d8ca5f95084dbf511d477e) and [release archive](https://github.com/zztimur/skill-forge/releases/tag/v2.1.0) SHA-256 `4c2c3bbb500c7a408cff75c0a814eb7f63144dbb40eaf2642f8942bd9544d4cf`. Run the CLI once with `--check` and once with `--check-linked`. Both print the same file counts. The linked check exits successfully with empty standard error on v2.1.0.
