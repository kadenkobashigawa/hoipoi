# Write an outline document

Write the outline as this JSON at `<W>/tree.json`:

```text
{"schema": 1, "tree": Node, "links": [["pointer id", "home id"]]}
Node = {"id": str, "name": str, "kind": "root" or "dir", "children": [Node]}
```

- `kind` is `root` on the top node and `dir` on every other node you write.
- `name` is the label, in title case. Code nodes from `tree.py` keep their real names.
- `id` stays the same across rebuilds, because saved cards are keyed by id. The path of names from
  the root works, such as `study/References/Cards`.

Every file and heading in the scope gets a place. Put each section's parts one layer below the
section, because `page.py` cuts a big map at its shallowest whole layer that fits. For each code
folder in the scope, run `uv run $S/tree.py <folder> -o <W>/<folder>.json` and put its `tree` node
in as a branch, unchanged.

A shared piece has one home. Each other place that names it gets a pointer leaf, a node with no
children, and a link from the pointer's id to the home's id.
