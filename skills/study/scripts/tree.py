#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "tree-sitter==0.26.0",
#     "tree-sitter-python==0.25.0",
#     "tree-sitter-javascript==0.25.0",
# ]
# ///
'''
tree.py writes the outline of one scope of a git repository as one JSON tree of its folders,
files, classes, functions and methods. The definitions come from each grammar package's own
queries/tags.scm.

Commands
--------
    tree.py SCOPE [-o FILE]
                         SCOPE is a path inside a git repository. It is a folder, a file, or
                         file:Symbol, dotted for nesting (page.py:card_html, a.py:Cls.meth). The
                         command writes the document to FILE, or to stdout without -o. The node
                         counts, the skipped counts and the warnings go to stderr. The command
                         exits 2 with `tree:` and the reason on stderr when it cannot outline,
                         stat or enter the scope, or cannot write the -o file.

Output
------
    {"schema": 1, "scope": str, "commit": str, "dirty": bool,
     "skipped": {".md": 3, "symlink": 1}, "warnings": [str], "tree": Node}
    Node = {"id", "name", "kind", "file"?, "lines"?, "children": [Node]}

    kind is root, dir, file, class, function or method. file (repo-relative) and lines
    ([start, end], 1-based, inclusive) are on file, class, function and method nodes, and on a
    root that is a file or a symbol. id is the repo-relative path to the node joined with '/'.
    A definition's id reads skills/study/scripts/page.py/card_html, and the repository root's id
    is '.'.
    A name repeated among siblings gets '~2', '~3' on its id by order, and keeps its name.
    scope is the argument with its links resolved, relative to the repository its target lies in.
    That repository is the one outlined. A link in the argument is followed the way it was typed.
    A scope matches git's spelling exactly, case included. Its path is a literal pathspec. A scope
    typed in another case than git's index or work tree spells it is refused, naming git's
    spelling, even where the filesystem ignores case.
    commit is HEAD. dirty is whether a tracked file under the scope has uncommitted changes.
    skipped counts the tracked files whose extension has no grammar, by extension ('' for none).
    It counts under 'symlink' each tracked symlink and each tracked file reached through one, and
    under 'submodule' each submodule. None of them is followed. warnings lists each file with
    syntax errors (its definitions are still kept), each tracked file missing from the working
    tree, and each file that cannot be stat'ed or read, with the reason.
'''

from __future__ import annotations

import argparse
import functools
import importlib
import json
import os
import secrets
import stat
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Literal, TypedDict

from tree_sitter import Language, Parser, Query, QueryCursor
from tree_sitter import Node as TSNode
from where import ScopeError as TreeError, git, split_scope, work_tree


Kind = Literal['root', 'dir', 'file', 'class', 'function', 'method']


class NodeBase(TypedDict):
    id: str
    name: str
    kind: Kind
    children: list[Node]


class Node(NodeBase, total=False):
    file: str
    lines: list[int]


class Document(TypedDict):
    schema: int
    scope: str
    commit: str
    dirty: bool
    skipped: dict[str, int]
    warnings: list[str]
    tree: Node


@dataclass(frozen=True)
class Lang:
    module: str
    extensions: tuple[str, ...]
    decorated_wrapper: str | None


@dataclass(frozen=True)
class Definition:
    name: str
    kind: Literal['class', 'function', 'method']
    start_byte: int
    end_byte: int
    start_line: int
    end_line: int


LANGS: tuple[Lang, ...] = (
    Lang('tree_sitter_python', ('.py',), 'decorated_definition'),
    Lang('tree_sitter_javascript', ('.js', '.mjs', '.cjs'), None),
)
KEPT = {'definition.class': 'class', 'definition.function': 'function',
        'definition.method': 'method'}
UNFOLLOWED = {'120000': 'symlink', '160000': 'submodule'}
WORDS = {'dir': ('folder', 'folders'), 'file': ('file', 'files'), 'class': ('class', 'classes'),
         'function': ('function', 'functions'), 'method': ('method', 'methods')}


def node(id: str, name: str, kind: Kind, children: list[Node], file: str | None = None,
         lines: list[int] | None = None) -> Node:
    out: Node = {'id': id, 'name': name, 'kind': kind}
    if file is not None:
        out['file'], out['lines'] = file, lines
    out['children'] = children
    return out


def scope_of(arg: str) -> tuple[Path, str, str, bool]:
    path, symbol, p, folder = split_scope(arg)
    top, rel = work_tree(path, p, folder)
    return top, rel, symbol, not folder


def tracked(repo: Path, rel: str) -> dict[str, str]:
    '''
    A path in a merge conflict is listed once per stage, and is kept once here.
    '''
    entries = (e.partition('\t') for e in git('ls-files', '-s', '-z', '--', rel, cwd=repo)
               .split('\0') if e)
    return dict(sorted((path, meta.split(' ', 1)[0]) for meta, _, path in entries))


def through_link(repo: Path, rel: str) -> bool:
    return os.path.realpath(repo / rel) != str(repo / rel)


def misspelled(repo: Path, rel: str) -> str:
    def same_entry_unlinked(w: str) -> bool:
        try:
            return (not through_link(repo, w)
                    and os.path.samestat(os.lstat(repo / w), os.lstat(repo / rel)))
        except OSError:
            return False

    n, want = rel.count('/') + 1, unicodedata.normalize('NFC', rel).casefold()
    leads   = {'/'.join(f.split('/')[:n]) for f in git('ls-files', '-z', cwd=repo).split('\0')}
    ways    = sorted(w for w in leads if unicodedata.normalize('NFC', w).casefold() == want
                     and same_entry_unlinked(w))
    return (f"{rel}: git tracks it as {' and '.join(ways)}; scopes match git's "
            'spelling exactly') if ways else ''


def grammar_for(path: str) -> Lang | None:
    return next((g for g in LANGS if PurePosixPath(path).suffix in g.extensions), None)


@functools.cache
def grammar(lang: Lang) -> tuple[Parser, Query]:
    mod      = importlib.import_module(lang.module)
    language = Language(mod.language())
    tags     = (Path(mod.__file__).parent / 'queries' / 'tags.scm').read_text()
    return Parser(language), Query(language, tags)


def syntax_errors(root: TSNode) -> int:
    count, stack = 0, [root]
    while stack:
        n = stack.pop()
        count += n.is_error or n.is_missing
        if n.has_error:
            stack.extend(n.children)
    return count


def definitions(lang: Lang, source: bytes) -> tuple[list[Definition], int]:
    '''
    A captured function that is the value or the right side of another capture is one
    definition with it, and only the outer one is kept. In `const g = function h() {}`, h is
    such a function. Two definitions can start at one byte, as x and f do in
    `var y = function f() {}.x = function () {}`, so the longer one sorts first.
    '''
    parser, query = grammar(lang)
    root          = parser.parse(source).root_node
    found: list[tuple[TSNode, Definition]] = []
    for _, caps in QueryCursor(query).matches(root):
        for cap, kind in KEPT.items():
            for n in caps.get(cap, []):
                wrapped = n.parent is not None and n.parent.type == lang.decorated_wrapper
                span = n.parent if wrapped else n
                name = caps['name'][0].text.decode(errors='replace')
                found.append((n, Definition(name, kind, span.start_byte, span.end_byte,
                                            span.start_point[0] + 1, span.end_point[0] + 1)))
    captured = {n.id for n, _ in found}

    def is_value(n: TSNode) -> bool:
        p = n.parent
        return p is not None and p.id in captured and any(
            v is not None and v.id == n.id
            for v in (p.child_by_field_name('value'), p.child_by_field_name('right')))

    defs = sorted((d for n, d in found if not is_value(n)),
                  key=lambda d: (d.start_byte, -d.end_byte))
    return defs, syntax_errors(root)


def suffixed(names: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    out = []
    for n in names:
        seen[n] = seen.get(n, 0) + 1
        out.append(n if seen[n] == 1 else f'{n}~{seen[n]}')
    return out


def nest(defs: list[Definition], file: str) -> list[Node]:
    top: list = []
    stack: list = []
    for d in defs:
        while stack and stack[-1][0].end_byte < d.end_byte:
            stack.pop()
        under_class = bool(stack) and stack[-1][0].kind == 'class'
        entry = (d, 'method' if d.kind == 'function' and under_class else d.kind, [])
        (stack[-1][2] if stack else top).append(entry)
        stack.append(entry)

    def nodes(entries: list, parent: str) -> list[Node]:
        out = []
        for (d, kind, kids), seg in zip(entries, suffixed([e[0].name for e in entries])):
            nid = f'{parent}/{seg}'
            out.append(node(nid, d.name, kind, nodes(kids, nid), file,
                            [d.start_line, d.end_line]))
        return out

    return nodes(top, file)


def file_node(source: bytes, rel: str, lang: Lang) -> tuple[Node, int]:
    defs, errors = definitions(lang, source)
    last         = source.count(b'\n') + (not source.endswith(b'\n'))
    name         = PurePosixPath(rel).name
    return node(rel, name, 'file', nest(defs, rel), rel, [1, last]), errors


def dir_tree(root: Node, files: list[Node]) -> None:
    dirs  = {root['id']: root}
    depth = 0 if root['id'] == '.' else len(PurePosixPath(root['id']).parts)
    for f in files:
        parts, parent = PurePosixPath(f['id']).parts, root
        for i in range(depth + 1, len(parts)):
            did = '/'.join(parts[:i])
            if did not in dirs:
                dirs[did] = node(did, parts[i - 1], 'dir', [])
                parent['children'].append(dirs[did])
            parent = dirs[did]
        parent['children'].append(f)
    for d in dirs.values():
        d['children'].sort(key=lambda c: c['name'])


def pick_symbol(file: Node, symbol: str) -> Node:
    at = file
    for i, part in enumerate(symbol.split('.')):
        segs = [c['id'].rsplit('/', 1)[1] for c in at['children']]
        if part not in segs:
            where = '.'.join(symbol.split('.')[:i]) or 'the top level'
            raise TreeError(f"{file['file']}: no {symbol}; names under {where}: "
                            f"{', '.join(segs) or 'none'}")
        at = at['children'][segs.index(part)]
    return at


def outline(arg: str) -> Document:
    repo, rel, symbol, is_file = scope_of(arg)
    entries = tracked(repo, rel)
    if not entries and (wrong := misspelled(repo, rel)):
        raise TreeError(wrong)
    skipped: dict[str, int] = {}
    warnings, files = [], []
    for f, mode in entries.items():
        path = repo / f
        lang = grammar_for(f)
        link = UNFOLLOWED.get(mode) or ('symlink' if through_link(repo, f) else '')
        if link or lang is None:
            key = link or PurePosixPath(f).suffix
            skipped[key] = skipped.get(key, 0) + 1
            continue
        try:
            source = path.read_bytes() if stat.S_ISREG(path.lstat().st_mode) else None
        except (FileNotFoundError, NotADirectoryError):
            source = None
        except OSError as e:
            warnings.append(f'{f}: cannot be read: {e.strerror}')
            continue
        if source is None:
            warnings.append(f'{f}: tracked but missing from the working tree')
            continue
        n, errors = file_node(source, f, lang)
        if errors:
            warnings.append(f"{f}: {errors} syntax error{'s' if errors > 1 else ''}")
        files.append(n)
    if is_file:
        held = UNFOLLOWED.get(entries.get(rel, ''))
        if held:
            raise TreeError(f"{rel}: a {held} in git's index, and those are never followed")
        if not files:
            raise TreeError(warnings[0] if warnings else
                            f'{rel}: not tracked by git, or its extension has no grammar')
        tree: Node = dict(pick_symbol(files[0], symbol) if symbol else files[0], kind='root')
    elif not entries:
        raise TreeError(f'no tracked files under {rel}')
    else:
        tree = node(rel, repo.name if rel == '.' else PurePosixPath(rel).name, 'root', [])
        dir_tree(tree, files)
    return {'schema': 1, 'scope': f'{rel}:{symbol}' if symbol else rel,
            'commit': git('rev-parse', 'HEAD', cwd=repo).removesuffix('\n'),
            'dirty': bool(git('status', '--porcelain', '--untracked-files=no', '--', rel,
                              cwd=repo)),
            'skipped': dict(sorted(skipped.items())), 'warnings': warnings, 'tree': tree}


def write(out: Path, text: str) -> None:
    tmp = out.parent / f'.{out.name}.{secrets.token_hex(4)}.tmp'
    try:
        f = open(tmp, 'x', encoding='utf-8')
    except OSError as e:
        raise TreeError(f'{out}: {e.strerror}') from e
    try:
        with f:
            f.write(text)
        os.replace(tmp, out)
    except OSError as e:
        raise TreeError(f'{out}: {e.strerror}') from e
    finally:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass


def report(doc: Document) -> None:
    counts = dict.fromkeys(WORDS, 0)
    stack  = list(doc['tree']['children'])
    while stack:
        n = stack.pop()
        counts[n['kind']] += 1
        stack.extend(n['children'])
    print('tree: ' + ', '.join(f'{c} {WORDS[k][c != 1]}' for k, c in counts.items()),
          file=sys.stderr)
    for label, links in (('skipped with no grammar', False), ('skipped, not followed', True)):
        counted = [f"{k or 'no extension'} {c}" for k, c in doc['skipped'].items()
                   if (k in UNFOLLOWED.values()) == links]
        if counted:
            print(f'tree: {label}: ' + ', '.join(counted), file=sys.stderr)
    for w in doc['warnings']:
        print(f'tree: warning: {w}', file=sys.stderr)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog='tree.py', description='the outline of one scope of a git '
                                 'repository, as one JSON tree')
    ap.add_argument('scope', help='folder, file, or file:Symbol inside a git repository')
    ap.add_argument('-o', '--out', type=Path, default=None, help='write here; default stdout')
    args = ap.parse_args(argv)
    try:
        doc  = outline(args.scope)
        text = json.dumps(doc, indent=1) + '\n'
        if args.out:
            write(args.out, text)
    except TreeError as e:
        print(f'tree: {e}', file=sys.stderr)
        return 2
    if not args.out:
        sys.stdout.write(text)
    report(doc)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
