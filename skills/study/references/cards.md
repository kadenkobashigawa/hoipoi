# How to write, save and refresh hover cards

## What a card holds

The page builder builds every map bare, so write cards only when the person asks. A card explains
one tip, a node with no children or only pointer leaves, in a box that opens when the person hovers
it. No other node gets a card, and a pointer leaf's card lives at its home. The card covers its tip
only, with no callers, sibling tips, other branches, files or line numbers. It comes from the
source, not the lecture, so it stands alone.

## Write each card

1. Read the tip's source: the function or class body at the tree's file and line range, or the
   section of the skill or note.
2. Read the tip's path from the root as a newcomer would, and list what it leaves unanswered: an
   undefined word, a missing reason, a jump between steps.
3. Answer those in 3 to 5 lines of 60 to 90 words in all, one idea per line, each opening with a
   short bold lead phrase. Define a term before you lean on it, keep any analogy next to the real
   names, and say so when the source can't answer. Write through the unslop skill
   (`~/.claude/skills/unslop/SKILL.md`), with real names for code.

## Save and reuse

`<W>/cards.json` maps node id to card text. A `tree.py` node's id is its repo-relative path, such as
`scripts/page.py/card_html`, and an outline node's id is the one you gave it. Separate lines with
`\n`. Bold, `**lead phrase**`, is the only markup the page keeps. Write each card once, reuse it
every time the map opens, and never commit cards.

After saving, rebuild until the page builder reports no refusal and no warning. It refuses a card
on a pointer leaf or on a node with a child that isn't one, and warns about an id that names no
node. That id usually belongs to a node that was renamed or moved, so tell the person which card it
is and offer to move it to the node that now covers its source. Never drop it or leave it under the
old id.

A saved card stays as written until the person asks for a rewrite. If one no longer matches its
source, say so and explain the tip from the current source.

## Many tips

For more than about 20 tips, give one subagent per file, or per sub-map of a skill or note, this
file and its tips' ids and sources, and have it return node id to card text. Check each card
against its source before you save it, and rewrite any that adds a fact or strays from its tip.
