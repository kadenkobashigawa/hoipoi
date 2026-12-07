# hoipoi

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Install

hoipoi needs [Claude Code](https://claude.com/claude-code), `git` and `python3`.

1. Clone it outside `~/.claude`:

   ```bash
   git clone https://github.com/kadenkobashigawa/hoipoi.git ~/hoipoi
   ```

2. Run the installer:

   ```bash
   ~/hoipoi/install.sh
   ```

   The terminal shows one line per link and one for the hook:

   ```
   linked    /Users/you/.claude/skills/how
   linked    /Users/you/.claude/agents/reader.md
   hooked    /Users/you/.claude/settings.json
   ```

3. Start a new Claude Code session and type `/how`.

## Usage

| Skill | What it does | From |
|---|---|---|
| `/how` | Explains how part of a codebase works, with one read-only subagent that explores and explains. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/why` | Explains why code is the way it is, from the commits and PR discussions behind it, citing what the authors wrote. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/unslop` | Edits writing to cut the habits that make it read as AI-written, keeping its meaning and tone. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/in-your-own-words` | Restates what Claude thinks your goals are and what problem you're solving, so a misread shows before any work starts. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/arena` | Has several agents attempt the same job, has a judge from another company score them, then builds one verified result from the best. Its Claude Code patch is `adapter/arena.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/blast-radius` | Finds what a change could break outside its diff, and proves the one fact that makes it safe by running real code. Its Claude Code patch is `adapter/blast-radius.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/architect` | Sketches two shapes for a change (types, signatures, module boundaries) before any code, and picks the one where each piece of state has one owner. Its Claude Code patch is `adapter/architect.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/interrogate` | Has adversary agents from Anthropic and OpenAI try to break a change or design, and reports only the findings a run proves. Its Claude Code patch is `adapter/interrogate.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/no-comments` | Sends the comment-sicko agent to strip comments that explain what code should show, then removes the workarounds they excused with the smallest root-cause fix, and offers checks for real constraints. Its Claude Code patch is `adapter/no-comments.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/no-prose` | Audits agent-facing text (CLAUDE.md, AGENTS.md, skills, rules): deletes what code already shows, turns enforceable rules into checks, and prunes the rest by a blinded experiment that follows poteto-mode's eval playbook. Its Claude Code patches are `adapter/no-prose.md` and `adapter/eval.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/sharpen` | Makes a task deeper, not bigger: says what a top professional would do, what raw material they'd start from, which methods they'd use and what would prove the result right, then rewrites your prompt to ask for that. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/reframe` | Teaches the expert words for what you're building, each with a linked real-world use, borrows words from neighboring fields that solved the same problem, then rewrites your description in them. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/technical-writing` | A writing standard for docs, RFCs, READMEs, PR descriptions and commit messages: one Diátaxis mode per document, then Google developer style, STE and Global English sentence rules, then unslop. Its Claude Code patch is `adapter/technical-writing.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/bro` | Restates the last message in plain words, with no jargon, like one person talking to another. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/ketchup` | Catches you up on what changed in the chat since your last message, in bro's plain voice with small visuals, and lists every call waiting on you with a pick, evidence and risk. Its Claude Code patch is `adapter/ketchup.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/teach` | Explains a body of work plainly at your pace: runs how and why, blends what they find into one explanation, builds diagrams up one piece at a time, and writes through unslop. Its Claude Code patch is `adapter/teach.md`. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `principle-*` | Short rules that other skills cite by name: laziness-protocol, redesign-from-first-principles, prove-it-works, separate-before-serializing-shared-state, fix-root-causes and encode-lessons-in-structure. | [pstack](https://github.com/cursor/plugins/tree/main/pstack) |
| `/domain-modeling` | Builds a project's shared vocabulary while you design: challenges vague or clashing terms, keeps `GLOSSARY.md` current, and records hard-to-reverse decisions as ADRs. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/grilling` | Interviews you about a plan in rounds, each question with a recommended answer, looking facts up itself and leaving the decisions to you, until you confirm a shared understanding. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/codebase-design` | Gives Claude one vocabulary for code structure (module, interface, depth, seam, adapter), with guides for deepening shallow modules and for comparing several radically different interfaces. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/improve-codebase-architecture` | Finds shallow modules in the code that changes most, shows refactor candidates as an HTML report with before-and-after diagrams, then grills you on the one you pick. It never changes code. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/code-review` | Reviews the changes since a point you name on two axes, in two fresh agents: the repo's written standards plus 12 Fowler smells, and the issue or spec it was built for. It reports them side by side, never merged. It replaces Claude Code's built-in /code-review. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/research` | Hands one question to a background agent that checks it against primary sources (official docs, source code, specs) and writes one Markdown note citing a source for each claim. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/prototype` | Builds throwaway code to answer one design question: a single clickable HTML file for a logic question, or 3 to 5 very different layouts switched by `?variant=` for a UI question. The winning decision goes into the real code; the prototype goes to a throwaway branch. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/setup-matt-pocock-skills` | One-time setup per repo for Matt's skills: picks the issue tracker (GitHub, GitLab or local Markdown), sets the `GLOSSARY.md` and ADR layout, writes `docs/agents/` and adds an `## Agent skills` block to CLAUDE.md. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/wayfinder` | Plans work too big for one session as a map of decision tickets on the issue tracker (research, prototype, grilling or task), settling one ticket per session until nothing is left to decide. It plans; it doesn't build. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/writing-for-agents` | A reference for writing anything an agent reads (skills, CLAUDE.md, docs reached by a pointer): wording the lines that say when to reach material, what stays inline and what moves behind a pointer, clear "done" criteria, and pruning. It starts itself whenever a skill or CLAUDE.md is written. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/pr` | The template for a PR body: a Summary with the smallest visual that makes the point, before-and-after Evidence, and Merge Danger (one-way or two-way door, and blast radius). It starts itself whenever a PR body is written. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/tdd` | The red-then-green loop: one failing test, then just enough code to pass it, only at seams agreed with you first. It bans tests tied to internals, tests that recompute the expected answer, and writing all the tests before the code; mocks go only at system edges. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/diagnosing-bugs` | A loop for hard bugs and slowdowns: first build a fast, repeatable command that fails on this exact bug, then shrink the repro, rank testable guesses, probe one variable at a time, and fix it with a regression test. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/to-spec` | Turns the conversation into a spec without interviewing you: agrees the test seams with you, then publishes problem, solution, user stories, implementation and testing decisions, and out-of-scope to the tracker. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/to-tickets` | Splits a spec or plan into thin end-to-end tickets, each with its blocking tickets, checks the split with you, then publishes them to the tracker. A wide refactor is sequenced as expand, migrate in batches, then contract. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/implement` | Builds one ticket or a spec with tdd at the agreed seams, runs the type checker and tests, commits to the current branch, then runs code-review and commits the fixes on top. Branch off main first. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/retro` | Reviews one coding session and ranks fixes to the agent's setup: navigation, automated checks, coding standards, AGENTS.md size, expensive tool calls, no-op instructions and missing information. It suggests; it changes nothing. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/wizard` | Writes a throwaway bash script that walks you through steps only you can do (credentials, CI secrets, a third-party dashboard, a cutover), capturing each value and writing it to `.env` or GitHub secrets. You run it; the agent doesn't. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/git-guardrails-claude-code` | Sets up a Claude Code hook that blocks dangerous git commands (push, hard reset, forced clean, `branch -D`, discarding all changes with checkout or restore) before they run, for one project or all of them. The hook needs `jq`. | [Matt Pocock's skills](https://github.com/mattpocock/skills) |
| `/robovac` | One cleanup pass over a target you name or the project's hot spots: sweep bins leftovers, the docs are checked against the code and their writing rules, and one code problem is fixed, all left as diffs for one yes or no. Its hooks feed the Robovac Mac app in `apps/robovac-widget`. | [hoipoi](https://github.com/kadenkobashigawa/hoipoi) |
| `/sweep` | Moves a git project's proven leftovers (tagged caches, `__pycache__`, identical iCloud " 2" copies, merged idle worktrees and branches, ignored build output, OS and editor junk) into a bin under `~/.sweep`, lists what may be clutter, and empties bin batches older than 30 days. robovac runs it as its first step. | [hoipoi](https://github.com/kadenkobashigawa/hoipoi) |
| `/study` | Builds an interactive mind map of one scope (code, a skill or notes) beside the chat, then walks you through it or writes hover cards for it. | [hoipoi](https://github.com/kadenkobashigawa/hoipoi) |
| `/write-report` | Writes a report or manual in Markdown and renders it to a numbered US Letter PDF and a matching web page, with a title page, contents with real page numbers, appendices and a glossary. | [hoipoi](https://github.com/kadenkobashigawa/hoipoi) |

Skills from other authors stay unmodified under `upstream/`. Each one written for another tool has
a Claude Code patch in `adapter/`, which Claude reads before it runs the skill.

## Thanks

[pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan
([@poteto](https://github.com/poteto)).

[skills](https://github.com/mattpocock/skills) by Matt Pocock
([@mattpocock](https://github.com/mattpocock)).

## License

MIT © Kaden Kobashigawa. See [LICENSE](LICENSE). Skills under `upstream/` keep their own licenses.
