# Verify the Supabase Postgres skill

On December 11, 2026, all 36 regular files in the Supabase Postgres Best Practices v0.1.9 release asset matched the corresponding source files byte for byte. The comparison found zero missing, changed or extra files. A separate Hermes installer report describes dropping supporting files during direct-URL installation. The published tarball examined here contains its references. [Report](https://abelo9996.github.io/skill-parcel/supabase-postgres.html) · [Installer issue](https://github.com/NousResearch/hermes-agent/issues/35125)

Run `skill-parcel --supabase --check --html supabase.html` after installation. The command verifies both downloads, reads only the selected skill in the source archive and compares every file against the separately published asset. A clean result exits 0.

| Input | Pinned identity |
| --- | --- |
| Git revision | [544bfc56c89afe2b87b20017a59b2c6e9502a1fb](https://github.com/supabase/agent-skills/tree/544bfc56c89afe2b87b20017a59b2c6e9502a1fb/skills/supabase-postgres-best-practices) |
| Source tar.gz SHA-256 | `aa2aff26eddf7df67d9d94edb253a933ac9ad91b130ee8e9be60fe4736f371d9` |
| [Published tar.gz](https://github.com/supabase/agent-skills/releases/tag/v0.1.9) SHA-256 | `b7fc538bc4319134b295f2e8c01f9b1ccca7e63e4666f11b81de8b7f944cf187` |

An independent check can clone the pinned Git revision and pass its skill directory and the original release asset as the two positional arguments. GitHub can regenerate source archives. A changed digest stops the built-in example for review. The measurement covers package contents only. Agent behavior and installer behavior require separate tests.
