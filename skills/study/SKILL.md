---
name: study
description: "Builds an interactive mind map of one scope (code, a skill or notes) beside the chat, then walks through it or writes hover cards for it. Use on /study or a mind map request. A walkthrough with no map is not study's."
argument-hint: "[folder, file, skill or notes]"
---

# study

`/study <scope>` maps one idea that has many parts: a page of boxes that open branch by branch,
with a hover card on each tip. Open it beside the chat, name its top branches in one line, and
wait for the person to name one.

`S=${CLAUDE_SKILL_DIR}/scripts`. You run every command, and never do a script's part by hand.
`where.py` prints one JSON line: `w` is W, the folder for this map's files and cards, and `url` is
the page. Write `<W>` out in full in each command, never in a shell variable, and leave W and every
`.gitignore` to the script.

## Build the map

1. **Check for uv.** If `command -v uv` prints nothing, ask the person once to install it with
   `curl -LsSf https://astral.sh/uv/install.sh | sh`, and run that on a yes. Use
   `$HOME/.local/bin/uv` if `uv` is still not on `PATH`.
2. **Find W:** `python3 $S/where.py <scope>`, in a Bash call of its own. On exit 2, tell the person
   the reason it prints, and stop.
3. **Write the outline** at `<W>/tree.json`.
   - For code: `uv run $S/tree.py <scope> -o <W>/tree.json`, with the scope spelled as the disk
     spells it. If stderr's `tree: skipped with no grammar:` line names `.md`, write it as for
     Markdown instead.
   - For a skill, notes or other Markdown: read every file `python3 $S/where.py <scope> --files`
     lists, and write it as `references/outline.md` says.
4. **Build the page:** `python3 $S/page.py <W>/tree.json -o <W>/map.html`, adding
   `--cards <W>/cards.json` once cards exist. On exit 2, fix the file it names and build again.
5. **Open it and wait,** as `references/teaching.md` says. In Claude Code, open `url` in the
   Browser pane. In Cowork, follow `references/cowork.md` instead of steps 1 to 4.

## Walk through or write cards

Load the reference for what the person asks.

| The person | Load |
|---|---|
| names a branch, asks what something does, or wants the next part of a course | `references/teaching.md` |
| asks for cards on a map or a branch | `references/cards.md` |
| wants to learn a subject from its foundations, lesson by lesson | `references/ground-up.md`, then `references/lesson-build.md` to build each lesson |
| wants a lesson to draw on a YouTube video | `references/video-capture.md` |
| studies from a map that grows with a course | `references/map-style.md` |

All maps of a set share one cards file, `<W>/cards.json`, keyed by node id. After you save cards,
build the page again and reopen it.
