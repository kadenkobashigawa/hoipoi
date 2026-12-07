# study

study turns a codebase, a skill or a folder of notes into an interactive mind map beside the chat,
then walks you through it. It can also teach a subject from its foundations, lesson by lesson.

## Run it

Type `/study` and a folder, a file or a skill. study needs uv, and Claude asks before installing
it. In Claude Code the map opens in the Browser pane. In Cowork, connect the folder first, and the
map opens as an artifact.

Maps and cards are kept in a `.study/` folder that git ignores.

## Use the map

- Click a box to open or close it. Cmd-click opens every level under it (Ctrl-click off a Mac).
- Hover a box to see its card, if it has one.
- A stacked box opens that branch's own map. The breadcrumb at the top leads back.
- The buttons at the bottom switch the layout, zoom, fit the map and switch light or dark.

## Learn from it

- Name a branch, and Claude explains it from the top down, a few parts at a time, from the source.
- Ask for cards, and Claude writes a short card for each tip of the map.
- Ask to learn a subject from the ground up, and Claude builds a course: notes checked against
  sources, frames from videos, and a map that grows with each lesson.
