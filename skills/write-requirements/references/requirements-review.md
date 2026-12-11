# Reviewing the requirements

A reviewer from another vendor, which did none of the work, reviews the finished
document.[^independent] Give it the document and [requirements-writing.md](requirements-writing.md).
Run it read-only with web search:

`codex --search exec --skip-git-repo-check -m gpt-6.2-astra -s read-only -C <folder of the two files> -o <file> "<brief>" < /dev/null`

If Astra fails, use `-m gpt-6.2-sol`. If Codex is missing, use a fresh subagent and say so in the
report. The brief asks for findings by requirement ID:

1. Each rule in requirements-writing.md that a requirement breaks.
2. Each source that does not say what the requirement or its rationale claims. It opens every
   source.
3. Each gap: an area on FDA's or NASA's list, or a hazard, with no requirement and no line in "Not
   covered", and each value a tester would have to assume.[^gaps]

Fix each finding, or take it back to research or to the owner, and review again. Done when a
review reports nothing.

[^independent]: FDA, *General Principles of Software Validation* (2002), 4.9: "Self-validation is
    extremely difficult. When possible, an independent evaluation is always better". Another
    approach is to assign "internal staff members that are not involved in a particular design or
    its implementation". <https://www.fda.gov/media/73141/download>
[^gaps]: The lists: FDA, *General Principles of Software Validation*, 5.2.2, "Typical software
    requirements specify the following", and NASA SP-2016-6105 Rev 2, Appendix C.4, "Are any
    requirements missing?" <https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/>
    IEEE, *SWEBOK Guide* v4.0a (2024), 4.3: "Natural languages are inherently ambiguous, but test
    case language is not." <https://ieeecs-media.computer.org/media/education/swebok/swebok-v4.pdf>
