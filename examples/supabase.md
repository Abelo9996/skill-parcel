# Verify the Supabase Postgres skill

On December 11, 2026, all 36 regular files in the Supabase Postgres Best Practices v0.1.9 release asset matched the corresponding source files byte for byte. The comparison found zero missing, changed or extra files. A separate Hermes installer report describes dropping supporting files during direct-URL installation. The published tarball examined here contains its references. [Report](https://abelo9996.github.io/skill-unbox/supabase-postgres.html) · [Installer issue](https://github.com/NousResearch/hermes-agent/issues/35125)

Run `skill-unbox --supabase --check --html supabase.html` after installation. The command verifies both downloads, reads only the selected skill in the source archive and compares every file against the separately published asset. A clean result exits 0.

| Input | Pinned identity |
| --- | --- |
| Git revision | [544bfc56c89afe2b87b20017a59b2c6e9502a1fb](https://github.com/supabase/agent-skills/tree/544bfc56c89afe2b87b20017a59b2c6e9502a1fb/skills/supabase-postgres-best-practices) |
| Source tar.gz SHA-256 | `aa2aff26eddf7df67d9d94edb253a933ac9ad91b130ee8e9be60fe4736f371d9` |
| [Published tar.gz](https://github.com/supabase/agent-skills/releases/tag/v0.1.9) SHA-256 | `b7fc538bc4319134b295f2e8c01f9b1ccca7e63e4666f11b81de8b7f944cf187` |

To compare the two downloads yourself, save the [source archive](https://codeload.github.com/supabase/agent-skills/tar.gz/544bfc56c89afe2b87b20017a59b2c6e9502a1fb) as `source.tar.gz` and the [published release asset](https://github.com/supabase/agent-skills/releases/download/v0.1.9/supabase-postgres-best-practices.tar.gz) as `release.tar.gz`. Check the digests above, then run:

```sh
skill-unbox source.tar.gz release.tar.gz --source-root agent-skills-544bfc56c89afe2b87b20017a59b2c6e9502a1fb/skills/supabase-postgres-best-practices --check
```

GitHub can regenerate source archives. A changed digest stops the built-in example for review. The measurement covers package contents. Agent behavior and installer behavior require separate tests.
