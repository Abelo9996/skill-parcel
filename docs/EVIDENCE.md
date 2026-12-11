# Why compare the archive with its source?

Skill maintainers need a release check each time they package instructions with templates, reference files or scripts. A valid SKILL.md in Git can still reach users without those files.

| Report | Failure observed |
| --- | --- |
| [Anthropic knowledge-work plugins, October 10, 2026](https://github.com/anthropics/knowledge-work-plugins/issues/1298) | The packaging command reported success but wrote an empty ZIP for a skill under a hidden parent directory. |
| [NVIDIA Nanolize, December 9, 2026](https://github.com/NVlabs/nanolize/issues/20) | The plugin ZIP omitted documents linked by its skills. Some links cross a skill directory boundary, which this single-skill check does not follow. |
| [Poindexter, October 10, 2026](https://github.com/Glad-Labs/poindexter/issues/1133) | The source tree contained skill prompt packs, but the Python wheel omitted them after a namespace change. The installed package lost those skills. |
| [Hermes Agent, May 30, 2026](https://github.com/NousResearch/hermes-agent/issues/35125) | A direct-URL installation of Supabase’s Postgres skill copied its entry point and omitted its reference files. This was an installer issue, separate from the upstream release archive. |

Use `--check-linked` to fail a release job when the entry point or a referenced source file differs from the archive. Reinclude the source files or correct their references, rebuild, and repeat the check. Supabase’s published archive provides an independent positive control. [Published release](https://github.com/supabase/agent-skills/releases/tag/v0.1.9)

The Agent Skills reference validator checks whether a source directory follows the specification. This tool compares the bytes that shipped with the tagged source and can gate on reachable differences. The reports above establish demand for this check. They are independent of adoption of this project. [Reference tooling](https://github.com/agentskills/agentskills/tree/main/skills-ref)
