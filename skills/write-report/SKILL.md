---
name: write-report
description: "Writes a report or manual in Markdown and renders it to a numbered US Letter PDF and a matching web page, with a title page, a contents page with real page numbers, appendices and a glossary. Use when asked to \"write a report\", \"make a manual\" or \"turn these notes into a PDF\", or for another report or manual delivered as a PDF. Not for an invoice, a letter or a CV, and not for a README, docstrings or docs kept as Markdown in a repository."
---

# write-report

A report is one Markdown file, or several joined by `!include`. One command numbers it and prints
it with headless Chrome until the contents page numbers match the body. The look is fixed:
`references/design.md` describes it and gives its reasons, and `references/layout-research.md` has
the research behind them.

Set `R=$(cd "${CLAUDE_SKILL_DIR}" && pwd -P)` first. The renderer is
`python3 "$R/scripts/report.py"`.

## Steps

1. **Preflight.** Run the renderer with `--check`. It names any missing tool and how to install it.
   No font ships with the skill, so on a machine without Times the page count can differ from a
   Mac's.
2. **Read the subject.** Read the code, records and notes the report is about. Name the reader in
   one sentence, and what they will do with the report.
3. **Outline.** Write the `#` chapters in the order the reader needs them, never in the order the
   work happened. Put known problems in one chapter of their own, sources in `# References`,
   supporting research in `# Appendix: <title>` parts, and terms in `# Glossary`.
4. **Write** the report, by default at `docs/reports/<name>.md`, in the format of
   `references/format.md`. The title, author, release and date go in its front matter, and nothing
   is configured per project. When converting existing docs, never paste: for each claim, find the
   code, test or commit that proves it now, correct a claim that fails, drop one nothing proves,
   and name the commit you checked against in the introduction.
5. **Prose pass.** Apply `~/.claude/skills/technical-writing/SKILL.md` and
   `~/.claude/skills/unslop/SKILL.md` to every file of the report.
6. **Wordmark, if the project has a logo.** Run `python3 "$R/scripts/wordmark.py" <logo.svg>
   <beside-the-report>/wordmark.svg`, then add `wordmark: wordmark.svg` to the front matter. If it
   refuses the logo, its error says what to change in the logo's editor.
7. **Render.** Run the renderer on `<report.md>`. It writes `<report>.pdf` and a self-contained
   `<report>.html` beside the file (`--out <path-without-extension>` puts them elsewhere) and prints
   the page count. Each error names the file, the line and the fix; fix it and rerun.
8. **Look.** Open the PDF's title page, contents and one chapter page, and with a wordmark look at
   the title page at full zoom for seams and filled counters. Open the HTML and check the
   navigation panel. Report the two paths, the page count, and what you did not check.
