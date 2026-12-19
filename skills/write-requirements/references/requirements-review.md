# Reviewing the requirements

A reviewer from another vendor, which did none of the work, reviews the finished document
once.[^independent] Give it the document, [requirements-research.md](requirements-research.md) and
[requirements-writing.md](requirements-writing.md). Run it read-only with web search:

`codex --search exec --skip-git-repo-check -m gpt-6.2-astra -s read-only -C <folder of the files> -o <file> "<brief>" < /dev/null`

If Astra fails, use `-m gpt-6.2-sol`. If Codex is missing, use a fresh subagent and say so in the
report. The brief asks for findings by requirement ID:

1. Each characteristic in requirements-research.md that a requirement, or the set, lacks.
2. Each source that says something other than what its requirement claims. It opens every source.
3. Each rule in requirements-writing.md that a requirement breaks.

Fix each finding, except one that changes what a requirement means: take that to the owner. Done
when every finding is fixed or taken to the owner.

[^independent]: FDA, *General Principles of Software Validation* (2002), 4.9: "Self-validation is
    extremely difficult. When possible, an independent evaluation is always better".
    <https://www.fda.gov/media/73141/download>
