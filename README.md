# hoipoi

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

hoipoi is a set of Claude Code skills ported from pstack and Matt Pocock's skills, plus five of its own.

## Install

hoipoi needs [Claude Code](https://claude.com/claude-code), `git` and `python3`. Some skills need more:
git-guardrails-claude-code needs `jq`, study needs `uv`, and the Robovac app needs Apple's Command
Line Tools.

1. Clone it outside `~/.claude`:

   ```bash
   git clone https://github.com/kadenkobashigawa/hoipoi.git ~/hoipoi
   ```

2. Run the installer:

   ```bash
   ~/hoipoi/install.sh
   ```

   The installer prints one line per link and one line per hook that it adds to
   `~/.claude/settings.json`. A fresh install adds 13 hooks, and a later run adds none. This sample
   is shortened:

   ```
   linked    /Users/you/.claude/skills/how
   linked    /Users/you/.claude/skills/robovac
   linked    /Users/you/.claude/agents/reader.md
   hooked    UserPromptSubmit: [ -x "$HOME/.claude/skills/robovac/scripts/runs.py" ] && ...
   hooked    SessionStart: /Users/you/hoipoi/hooks/adapter-pointer.sh
   ```

3. Start a new Claude Code session and type `/how`.

## Usage

| Skill | What it does | From |
|---|---|---|
| `/how` | Explains how part of a codebase works, with one read-only subagent that explores and explains. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/why` | Explains why code is the way it is, from the commits and PR discussions behind it, citing what the authors wrote. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/unslop` | Edits writing to cut the habits that make it read as AI-written, keeping its meaning and tone. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/in-your-own-words` | Restates what Claude thinks your goals are and what problem you're solving, so a misread shows before any work starts. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/arena` | Has several agents attempt the same job, has a judge from another company score them, then builds one verified result from the best. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/blast-radius` | Finds what a change could break outside its diff, and proves the one fact that makes it safe by running real code. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/architect` | Sketches two shapes for a change before any code, as types, signatures and module boundaries, and picks the one where each piece of state has one owner. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/interrogate` | Has adversary agents from Anthropic and OpenAI try to break a change or design, and reports only the findings a run proves. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/no-comments` | Sends the comment-sicko agent to strip comments that explain what code should show, then removes the workarounds they excused with the smallest root-cause fix. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/no-prose` | Audits agent-facing text such as CLAUDE.md and skills, then deletes what the code already shows, turns enforceable rules into checks, and prunes the rest by a blinded experiment. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/sharpen` | Rewrites your prompt to ask for what a top professional would do, with the raw material, the methods and the proof that the result is right. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/reframe` | Teaches the expert words for what you're building, with real uses and words borrowed from neighboring fields, then rewrites your description in them. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/technical-writing` | Applies a layered writing standard of Diátaxis, Google developer style, STE, Global English and unslop to docs, READMEs, PR descriptions and commit messages. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/bro` | Restates the last message in plain words, with no jargon, like one person talking to another. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/ketchup` | Catches you up on what changed in the chat since your last message and lists every call waiting on you, with a pick, evidence and risk for each. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/teach` | Explains a body of work plainly at your pace, from what how and why find, with diagrams built up one piece at a time. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `principle-*` | Short rules that other skills cite by name: laziness-protocol, redesign-from-first-principles, prove-it-works, separate-before-serializing-shared-state, fix-root-causes and encode-lessons-in-structure. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/domain-modeling` | Builds a project's shared vocabulary while you design, keeping `GLOSSARY.md` current and recording hard-to-reverse decisions as ADRs. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/grilling` | Interviews you about a plan in rounds, each question with a recommended answer, until you confirm a shared understanding. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/codebase-design` | Gives Claude one vocabulary for code structure, such as module, interface, depth and seam, with guides for deepening shallow modules. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/improve-codebase-architecture` | Finds shallow modules in the code that changes most, shows refactor candidates as an HTML report, and grills you on the one you pick without changing code. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/code-review` | Reviews the changes since a point you name in two fresh agents, one against the repo's written standards and one against the issue or spec, and replaces Claude Code's built-in /code-review. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/research` | Hands one question to a background agent that checks it against primary sources and writes one Markdown note citing a source for each claim. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/prototype` | Builds throwaway code to answer one design question, as one clickable HTML file for a logic question or 3 to 5 different layouts for a UI question. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/setup-matt-pocock-skills` | Sets up a repo once for Matt's skills by picking the issue tracker, the `GLOSSARY.md` and ADR layout, and the `docs/agents/` files that CLAUDE.md points to. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/wayfinder` | Plans work too big for one session as a map of decision tickets on the issue tracker, and settles one ticket per session without building anything. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/writing-for-agents` | Guides how to write anything an agent reads, such as skills and CLAUDE.md, and starts itself whenever one of those is written. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/pr` | Gives the template for a PR body, with a Summary, before-and-after Evidence and Merge Danger, and starts itself whenever a PR body is written. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/tdd` | Runs the red-then-green loop of one failing test and then just enough code to pass it, only at seams you agreed, with mocks only at system edges. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/diagnosing-bugs` | Debugs hard bugs and slowdowns by building a fast command that fails on the exact bug, then testing ranked guesses one variable at a time, and fixes it with a regression test. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/to-spec` | Turns the conversation into a spec without interviewing you, agrees the test seams with you, and publishes the spec to the tracker. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/to-tickets` | Splits a spec or plan into thin end-to-end tickets with their blockers, checks the split with you, and publishes them to the tracker. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/implement` | Builds one ticket or spec test-first at the agreed seams, commits to the current branch, then runs code-review and commits its fixes on top. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/retro` | Reviews one coding session and ranks fixes to the agent's setup, without changing anything. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/wizard` | Writes a throwaway bash script that walks you through steps only you can do, such as credentials or a cutover, and saves each value to `.env` or GitHub secrets. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/git-guardrails-claude-code` | Sets up a Claude Code hook that blocks dangerous git commands, such as push and a hard reset, for one project or for all of them. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/robovac` | Runs one cleanup pass over a target you name or the project's hot spots, and leaves binned leftovers, doc fixes and one code fix as diffs for one yes or no. | this repo |
| `/sweep` | Moves a git project's proven leftovers, such as tagged caches and merged idle worktrees, into a bin under `~/.sweep`, and empties bin batches older than 30 days. | this repo |
| `/study` | Builds an interactive mind map of one scope, such as code, a skill or notes, beside the chat, then walks you through it or writes hover cards for it. | this repo |
| `/write-report` | Writes a report or manual in Markdown and renders it to a numbered US Letter PDF and a matching web page, with a title page, contents, appendices and a glossary. | this repo |
| `/write-requirements` | Researches a settled feature's requirements from primary sources, settles the open choices with you, writes them as sourced, testable shall-statements, and has a reviewer from another vendor check them. | this repo |

Skills from other authors stay unmodified under `upstream/`. Each one written for another tool has
a Claude Code patch in `adapter/`, which Claude reads before it runs the skill.

## Thanks

[pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan
([@poteto](https://github.com/poteto)).

[skills](https://github.com/mattpocock/skills) by Matt Pocock
([@mattpocock](https://github.com/mattpocock)).

## License

MIT © Kaden Kobashigawa. See [LICENSE](LICENSE). Skills under `upstream/` keep their own licenses.
