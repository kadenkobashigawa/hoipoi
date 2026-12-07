# Building a lesson before it's taught

Load this to build a lesson's notes and map before its first lecture.

## Build order

1. Plan the parts as [ground-up.md](ground-up.md) says.
2. Check every claim against a source you open, such as a textbook, official docs, a manufacturer's
   page or a university course. Where a source differs from the plan, the source wins and the plan
   changes first. A claim no source supports stays out of the notes; raise it in chat instead.
3. Find the video moment that shows each part and capture its frames, as
   [video-capture.md](video-capture.md) says. When no video shows a part, use the best diagram from
   a source, or leave the part without a picture.
4. Write the notes for every part, placing each frame in its part with its caption.
5. Build the map boxes for every part from the notes, as [map-style.md](map-style.md) says.
6. Run the technical-writing skill over the notes and the map boxes.

## Notes

The notes hold only the lesson: what each thing is, how it works, and its pictures, stated as
correct facts. Lay out the notes and their sources as the course's own study rules say.
Bookkeeping goes in chat: what has been taught, where sources disagree or fall short, and
*Inferred* labels.

Unless the course's rules say otherwise, the unit keeps one glossary page. Each lesson adds the
terms it teaches under `## Lesson N: <title>`, in the order it introduces them, one term per row.
A meaning is one full sentence ending in a period, such as "An atom is the tiny particle all matter
is made of.", with every abbreviation spelled out.

## Brief a build agent

Research, notes and frame capture can run in a background agent while the learner studies.

```text
Build Lesson <N>, "<title>", of <course> before it is taught. Don't commit.

Read first, in full: ground-up.md, lesson-build.md, video-capture.md and map-style.md in
<this skill's references folder>, then <the course's own study rules>, then the lessons already
taught: <paths>. <What the learner already knows, in one or two lines.>

Goal: <what the lesson should unlock, in one sentence, plus a rough outline>. Change the outline
where the breakdown or the sources say so.

Videos: <URLs and timestamps, if known>. Keepers go to <asset folder>, numbered after <the last
existing number>.

Deliverables:
1. <lesson file path>, shaped like <the previous lesson file>.
2. New source entries in <draft path>/lesson<N>-sources.md.
3. New glossary rows in <draft path>/lesson<N>-terms.md.
4. The map node in <draft path>/lesson<N>-map.json, ids starting <unit id>/<slug>/.
5. The video moment per part in <draft path>/lesson<N>-moments.md.
Leave the unit's front page and glossary alone; another agent may be editing them.

Reply briefly: the final parts, what you changed from the outline and why, the sources used,
anything a source contradicted, and the frames captured.
```

## Merge the lesson in

1. Raise with the learner anything a source contradicted or the agent left out.
2. Link the lesson from the unit's front page, and add its sources to the source list.
3. Add its glossary rows under a new heading for the lesson.
4. Add its map node after the previous lesson's, then rebuild and reopen the map as
   [map-style.md](map-style.md) says.
5. Commit, then tell the learner in a few lines what the lesson's parts are and what is ready.
