# Check one skill inside a bundle

The [Premise Workshop packing slip](https://abelo9996.github.io/skill-unbox/story-skills-premise.html) shows five matches. Its entry point and four reference files match the tagged source byte for byte. Select **Matched**, then open a file to compare its two SHA-256 fingerprints.

[Story Skills v0.26.0](https://github.com/danjdewhurst/story-skills/releases/tag/v0.26.0) ships 24 skill folders in one archive. This comparison covers only the `premise-workshop` folder. The other 23 skills have separate entry points.

If a bundle needs an explicit folder, skill-unbox prints candidate folders. Pass the full path shown within the archive to `--root` for the release or `--source-root` for the baseline.

## Reproduce the comparison

From a skill-unbox checkout, use an empty working directory for the download. Save the path to the CLI first.

```sh
parcel="$PWD/skill_unbox.py"
work=$(mktemp -d)
cd "$work" || exit 1
git clone --depth 1 --branch v0.26.0 https://github.com/danjdewhurst/story-skills.git source
git -C source rev-parse HEAD
gh release download v0.26.0 --repo danjdewhurst/story-skills --pattern all-skills.zip
python3 -c "import hashlib, pathlib; print(hashlib.sha256(pathlib.Path('all-skills.zip').read_bytes()).hexdigest())"
```

Compare the commit to `5176568c8e49c3b6c83f21ee1e6983970f6023ad` and the archive SHA-256 to `b106f2affb3518e2e531d0a0da22276baed3c23b5def59c83392e34f0b90f1db` before running the comparison.

```sh
python3 "$parcel" source/skills/premise-workshop all-skills.zip --root premise-workshop --check --html packing-slip.html --label "Story Skills v0.26.0 · Premise Workshop"
```

The command exits 0 with five matched, zero missing, zero changed and zero extra files. [Browse the pinned source folder](https://github.com/danjdewhurst/story-skills/tree/5176568c8e49c3b6c83f21ee1e6983970f6023ad/skills/premise-workshop) or [download the release archive](https://github.com/danjdewhurst/story-skills/releases/download/v0.26.0/all-skills.zip). To contribute another packing slip, include the source revision, archive digest, selected root and CLI counts.
