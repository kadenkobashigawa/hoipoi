# Writing a map that reads like the notes

Load this when a map grows with a course, lesson by lesson, and the learner reads it as a summary of
the notes.

## Show what's been taught, plus the current lesson

The map holds the lessons taught so far and the current lesson in full, built before its first
lecture. Nothing from a later lesson goes on the map. The map holds text only; pictures live in the
notes.

## Word every box as a name or a sentence

Unit, lesson and part boxes are names in Title Case, such as "Part 2: The Gate". Every other box
is one or two full sentences ending in a period, such as "Like charges push each other apart.",
because a topic name like "Charge" teaches nothing. For this kind of map, this replaces the
title-case labels in [outline.md](outline.md).

## Build the boxes from the notes

- Follow the finished notes: what they say, in the same order, in shorter sentences.
- One idea per box. A detail of the same idea, such as the unit it's measured in, stays in the box.
- A box never has exactly one child. A new layer is a group of two or more details that open up the
  box above it, and one appended fact belongs in the box above.
- Break each lesson down layer by layer until every box at the bottom is one point the learner
  understands.
- Start each id with the unit, such as `u01/transistor/gate`.

## Centre a branch only when asked, with a slow scripted drag

The page adds a glide after a fast drag, so a drag lands past where it was aimed.

1. Measure the branch's boxes with `getBoundingClientRect`.
2. Send the page a slow drag of exactly the offset: a `mousedown` on `#mmR`, ten `mousemove` events
   16 milliseconds apart, a pause of 150 milliseconds, then `mouseup`. The page skips the glide
   when the mouse rests for more than 80 milliseconds before release.
3. Take a screenshot to check the result.

Opening the map file again in the Browser pane opens a new tab, so close the old one.

## Leave the branches to the learner

The learner opens each branch while listening, so open a branch only to undo a rebuild, never
ahead of a lecture. A rebuild reloads the page and closes every branch. After a rebuild, reopen
what the learner had open before it, and nothing more:

1. Read each box's id and fold state with `d3.select(g).datum()`, searching both `#mmR` and `#mmL`
   and skipping copies with zero width.
2. Dispatch a `click` on the first `div` inside the `foreignObject` of one closed box at a time,
   about 500 milliseconds apart.
3. Zoom to the part the learner is on, not the whole map. Centre that part's boxes with the slow
   drag above, and zoom in with the page's zoom button (`+`) until they fill most of the view.
4. Take a screenshot to check.
