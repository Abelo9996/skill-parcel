# Launch draft

## Show HN

**Show HN: Check what actually shipped in an agent skill archive**

I built this for people publishing skills with reference files. It checks what arrived in the archive against tagged source and can block a release when a referenced file differs. It reads the files without running the skill, so it cannot tell you how an agent will behave. Try the Supabase release comparison in your browser. [Open the comparison](https://abelo9996.github.io/skill-parcel/supabase-postgres.html)

## Finding

A Hermes user reported losing the reference files when installing Supabase’s Postgres skill by URL. We checked a different part of that path. All 36 files in Supabase’s published v0.1.9 tarball matched the tagged source byte for byte. This isolates what shipped from what an installer later copied. The two observations concern different events and releases. [Methods and inputs](../examples/supabase.md)

## Communities

- Show HN accepts runnable projects. Its rule for authors is “Please don't ask friends to upvote or comment.” Link the working demo directly. [Show HN guidelines](https://news.ycombinator.com/showhn.html)
- Use the current r/Python monthly showcase thread. The moderator directs authors to “Post all of your code/projects/showcases/AI slop here.” Include the source, target audience and one reproducible result. [Moderator thread](https://www.reddit.com/r/Python/comments/1yctf4f/showcase_thread/)

## Directory submission

Awesome Agent Skills has a tooling section for authors. Its contribution guide accepts concise, linked entries by PR. The proposed entry is ready for the owner to review once the release name and install path are final. [Contribution rules](https://github.com/skillmatic-ai/awesome-agent-skills/blob/main/CONTRIBUTING.md) [Prepared README patch](awesome-list.patch)

## Timing

Abel chooses the date and posts personally. Leave at least two weeks between the two flagship launches, reserve the first six hours for replies, and respond to confirmed bugs with the fixing commit the same day. Recheck community rules and the live registry quickstart before posting. Record the launch link here, then review independent use after 30 days. If downloads are flat and outside issues and PRs total fewer than five, propose repositioning, merging, or archiving. [Impact record](IMPACT.md)
