#!/usr/bin/env python3
'''
report — read one report written in Markdown into a numbered tree, and render it to pdf and html.

    python3 report.py REPORT.md [--out BASE] [--check]

writes REPORT.pdf and REPORT.html beside REPORT.md, or BASE.pdf and BASE.html. --check only
confirms chrome and pdftotext. every fault exits 1 with one line naming the file, the line and
the fix. references/format.md is the input dialect this file reads.
'''

from __future__ import annotations

import argparse
import base64
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, NamedTuple, Optional, Union



KEYS     = ('title', 'author', 'release', 'date', 'wordmark')
REQUIRED = ('title', 'author', 'release', 'date')
ORDER    = {'chapter': 0, 'references': 1, 'appendix': 2, 'glossary': 3}
NOTES    = {'NOTE': 'Note', 'EXAMPLE': 'Example', 'WARNING': 'Warning'}
IMAGES   = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
            '.gif': 'image/gif', '.webp': 'image/webp'}
INCLUDE  = re.compile(r'!include\s+(\S.*?)\s*')
HEADING  = re.compile(r'(#+) +(.*?)\s*')
FIGURE   = re.compile(r'!\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(([^)\s]+)\)\s*')
LINK     = re.compile(r'(?P<code>`[^`]*`)|(?<!!)\[(?P<text>[^\]]+)\]\((?P<href>[^)\s]+)\)')
TERM     = re.compile(r'\*\*(.+?)\*\*\s*(?:—|–|:)\s*(.+)', re.S)


class ReportError(Exception):
    '''a fault in the input, carrying the file and line that caused it.'''

    def __init__(self, path: Path, line: int, message: str):
        super().__init__(f'{path}:{line}: {message}')
        self.path    = path
        self.line    = line
        self.message = message


class Line(NamedTuple):
    text: str
    path: Path
    no:   int


Kind     = Literal['chapter', 'references', 'appendix', 'glossary']
ListKind = Literal['ul', 'ol']
Item     = Union[str, tuple[str, tuple[ListKind, list[str]]]]
Block    = Union[tuple[Literal['p'], str],
                 tuple[ListKind, list[Item], list[Line]],
                 tuple[Literal['note'], str, str],
                 tuple[Literal['table'], str, list[str], list[list[str]]],
                 tuple[Literal['figure'], str, str],
                 tuple[Literal['code'], str],
                 tuple[Literal['heading'], str],
                 tuple[Literal['break']],
                 tuple[Literal['glossary'], list[tuple[str, str]]]]


class Target(NamedTuple):
    anchor: str
    label:  str
    line:   Line


Targets = dict[str, list[Target]]


class RawSection(NamedTuple):
    level: int
    title: str
    line:  Line
    lines: list[Line]


class RawPart(NamedTuple):
    kind:     Kind
    title:    str
    line:     Line
    intro:    list[Line]
    sections: list[RawSection]

    @property
    def name(self) -> str:
        return f'Appendix: {self.title}' if self.kind == 'appendix' else self.title


@dataclass
class RawItem:
    lines:  list[Line]
    nested: Optional[tuple[ListKind, list[list[Line]]]] = None


@dataclass(frozen=True)
class Meta:
    '''the front matter: title, author, release, date and an optional wordmark.'''

    title:    str
    author:   str
    release:  str
    date:     str
    wordmark: Path | None


@dataclass(frozen=True)
class Section:
    '''one numbered ## or ### heading and its blocks.'''

    level:  int
    number: str
    title:  str
    slug:   str
    anchor: str
    blocks: list[Block]


@dataclass(frozen=True)
class Part:
    '''one # heading: a chapter, the references, an appendix or the glossary.'''

    kind:     Kind
    number:   str
    title:    str
    slug:     str
    anchor:   str
    intro:    list[Block]
    sections: list[Section]


@dataclass(frozen=True)
class Report:
    '''the whole report: its meta and its parts in file order.'''

    meta:   Meta
    parts:  list[Part]
    source: Path


def slug(title: str) -> str:
    s = re.sub(r'[^\w\s-]', '', title.lower())
    return re.sub(r'\s+', '-', s.strip())


def anchor(number: str) -> str:
    return 's-' + number.replace('.', '-')


def front_matter(path: Path, text: str) -> tuple[Meta, int]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        raise ReportError(path, 1, 'no front matter: open the file with a --- line, then '
                                   'title:, author:, release: and date:, then ---')
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == '---')
    except StopIteration:
        raise ReportError(path, 1, 'front matter has no closing --- line') from None
    found = {}
    for i in range(1, end):
        if not lines[i].strip():
            continue
        m = re.fullmatch(r'(\w+):\s*(.*?)\s*', lines[i])
        if not m:
            raise ReportError(path, i + 1, f'not a key: value line: {lines[i]!r}')
        key, value = m[1], m[2]
        if key not in KEYS:
            raise ReportError(path, i + 1, f'unknown front matter key {key!r}; '
                                           f'the keys are {", ".join(KEYS)}')
        if key in found:
            raise ReportError(path, i + 1, f'front matter key {key!r} is given twice')
        found[key] = (value, i + 1)
    missing = [k for k in REQUIRED if not found.get(k, ('',))[0]]
    if missing:
        raise ReportError(path, 1, f'front matter is missing {", ".join(missing)}')
    wordmark = None
    if found.get('wordmark', ('',))[0]:
        value, no = found['wordmark']
        wordmark = (path.parent / value).resolve()
        if wordmark.suffix.lower() != '.svg' or not wordmark.is_file():
            raise ReportError(path, no, f'wordmark {value} is not an svg file beside the report '
                                        f'(looked for {wordmark})')
        root = re.search(r'<svg\b[^>]*>', wordmark.read_text())
        if not root or 'viewBox' not in root[0]:
            raise ReportError(path, no, f'wordmark {value} has no viewBox; run '
                                        'scripts/wordmark.py on it first')
    meta = Meta(*(found[k][0] for k in REQUIRED), wordmark=wordmark)
    return meta, end + 1


def expand(lines: list[Line], stack: tuple[Path, ...]) -> list[Line]:
    out, fence = [], None
    for line in lines:
        if line.text.startswith('```'):
            fence = None if fence else line
        m = None if fence else INCLUDE.fullmatch(line.text)
        if not m:
            out.append(line)
            continue
        target = (line.path.parent / m[1]).resolve()
        if not target.is_file():
            raise ReportError(line.path, line.no, f'!include {m[1]}: no such file ({target})')
        if target in stack:
            chain = ' -> '.join(p.name for p in stack[stack.index(target):] + (target,))
            raise ReportError(line.path, line.no, f'!include {m[1]} makes a cycle: {chain}')
        text = target.read_text().splitlines()
        if text and text[0].strip() == '---':
            raise ReportError(line.path, line.no, f'!include {m[1]}: an included file has no '
                                                  'front matter; only the main file carries it')
        out += expand([Line(t, target, i) for i, t in enumerate(text, 1)], stack + (target,))
    if fence:
        raise ReportError(fence.path, fence.no, 'code fence is never closed')
    return out


def split_parts(lines: list[Line]) -> list[RawPart]:
    parts, body, fence = [], None, False
    for line in lines:
        if line.text.startswith('```'):
            fence = not fence
        m = None if fence else HEADING.fullmatch(line.text)
        if m and len(m[1]) == 1:
            title = m[2]
            kind = {'References': 'references', 'Glossary': 'glossary'}.get(title, 'chapter')
            if title.startswith('Appendix:'):
                kind, title = 'appendix', title[len('Appendix:'):].strip()
                if not title:
                    raise ReportError(line.path, line.no, 'an appendix needs a title: '
                                                          '# Appendix: <title>')
            body = []
            parts.append(RawPart(kind, title, line, body, []))
        elif parts and m and len(m[1]) in (2, 3):
            body = []
            parts[-1].sections.append(RawSection(len(m[1]), m[2], line, body))
        elif parts:
            body.append(line)
        elif line.text.strip():
            raise ReportError(line.path, line.no, 'text before the first # heading; every '
                                                  'report starts with a # chapter')
    return parts


def number(raw: list[RawPart]) -> list[tuple[str, list[str]]]:
    out, chapters, letters, stage = [], 0, 0, 0
    for part in raw:
        kind, where = part.kind, part.line
        if ORDER[kind] < stage or (ORDER[kind] == stage and kind in ('references', 'glossary')):
            raise ReportError(where.path, where.no, f'"{where.text}" is out of order: chapters, '
                              'then one References, then appendices, then one Glossary')
        stage = ORDER[kind]
        if kind == 'chapter':
            chapters += 1
            num = str(chapters)
        elif kind == 'references':
            num = str(chapters + 1)
        else:
            num = chr(ord('A') + letters)
            letters += 1
        counts, nums = [0, 0], []
        for s in part.sections:
            if s.level == 2:
                counts = [counts[0] + 1, 0]
            elif counts[0] == 0:
                raise ReportError(s.line.path, s.line.no, '### with no ## above it in this part')
            else:
                counts[1] += 1
            nums.append('.'.join([num] + [str(c) for c in counts[:s.level - 1]]))
        out.append((num, nums))
    return out


def link_targets(raw: list[RawPart], numbers: list[tuple[str, list[str]]]) -> Targets:
    targets: Targets = {}
    for part, (num, nums) in zip(raw, numbers):
        word = 'Chapter' if part.kind in ('chapter', 'references') else 'Appendix'
        heads = [(part.name, num, f'{word} {num}', part.line)]
        heads += [(s.title, n, n, s.line) for s, n in zip(part.sections, nums)]
        for title, n, label, line in heads:
            targets.setdefault(slug(title), []).append(Target(anchor(n), label, line))
    return targets


def resolve_links(text: str, where: list[Line], targets: Targets) -> str:
    def to(m):
        if m['code'] is not None:
            return m[0]
        at = where[min(text[:m.start()].count('\n'), len(where) - 1)]
        href = m['href']
        if re.match(r'(https?|mailto):', href):
            return m[0]
        if not href.startswith('#'):
            raise ReportError(at.path, at.no, f'link {href} is dead in the pdf; link a heading '
                                              'as (#slug) or give a full https:// address')
        hits = targets.get(href[1:], [])
        if not hits:
            raise ReportError(at.path, at.no, f'no heading has the slug {href}; a slug is the '
                                              'heading lowercased, punctuation dropped, '
                                              'spaces as hyphens')
        if len(hits) > 1:
            lines = ', '.join(f'{h.line.path.name}:{h.line.no}' for h in hits)
            raise ReportError(at.path, at.no, f'{href} names {len(hits)} headings ({lines}); '
                                              'reword one of them')
        return f'[{m["text"]}](#{hits[0].anchor}) ({hits[0].label})'

    return LINK.sub(to, text)


def _items(chunk: list[Line]) -> list[RawItem]:
    items, nested = [], None
    for line in chunk:
        top = re.match(r'(?:-|\d+\.) (.*)', line.text)
        sub = re.match(r'\s{2,}(-|\d+\.) (.*)', line.text)
        if top:
            items.append(RawItem([line._replace(text=top[1])]))
            nested = None
        elif sub:
            if nested is None:
                nested = []
                items[-1].nested = ('ul' if sub[1] == '-' else 'ol', nested)
            nested.append([line._replace(text=sub[2])])
        elif nested:
            nested[-1].append(line._replace(text=line.text.strip()))
        else:
            items[-1].lines.append(line._replace(text=line.text.strip()))
    return items


def _figure_art(where: Line, caption: str, href: str) -> str:
    if re.match(r'\w+:', href):
        raise ReportError(where.path, where.no, f'figure {href} is not a local file; save it '
                                                'beside the report and name it by path')
    file = (where.path.parent / href).resolve()
    if not file.is_file():
        raise ReportError(where.path, where.no, f'figure {href}: no such file ({file})')
    kind = file.suffix.lower()
    if kind == '.svg':
        svg = file.read_text()
        start = svg.find('<svg')
        if start < 0:
            raise ReportError(where.path, where.no, f'figure {href} holds no <svg> element')
        return svg[start:].strip()
    if kind not in IMAGES:
        raise ReportError(where.path, where.no, f'figure {href}: use svg, png, jpg, gif or webp')
    data = base64.b64encode(file.read_bytes()).decode()
    alt = caption.replace('&', '&amp;').replace('"', '&quot;')
    return f'<img src="data:{IMAGES[kind]};base64,{data}" alt="{alt}">'


def blocks(lines: list[Line], targets: Targets) -> list[Block]:
    out, caption, i = [], None, 0

    def link(where):
        return resolve_links('\n'.join(ln.text for ln in where), where, targets)

    while i < len(lines):
        line = lines[i]
        text = line.text
        if not text.strip():
            i += 1
            continue
        if caption and not text.startswith('|'):
            raise ReportError(caption.path, caption.no, f'"{caption.text}" has no table after '
                                                        'it; put the | rows on the next lines')
        m = HEADING.fullmatch(text)
        if m:
            out.append(('heading', link([line._replace(text=m[2])])))
            i += 1
            continue
        if text.startswith('```'):
            end = next(j for j in range(i + 1, len(lines)) if lines[j].text.startswith('```'))
            out.append(('code', '\n'.join(ln.text for ln in lines[i + 1:end])))
            i = end + 1
            continue
        if text.strip() == '---':
            out.append(('break',))
            i += 1
            continue
        fig = FIGURE.fullmatch(text)
        if fig:
            art = _figure_art(line, fig[1], fig[2])
            out.append(('figure', link([line._replace(text=fig[1])]), art))
            i += 1
            continue
        if text.startswith('Table: '):
            caption = line
            i += 1
            continue
        end = i + 1
        while (end < len(lines) and lines[end].text.strip()
               and not lines[end].text.startswith(('#', '```', '![', 'Table: '))
               and lines[end].text.strip() != '---'):
            end += 1
        chunk, i = lines[i:end], end
        if text.startswith('|'):
            rows = []
            for ln in chunk:
                if re.fullmatch(r'\|[\s:|-]+\|', ln.text.strip()):
                    continue
                cells = [c.strip() for c in ln.text.strip().strip('|').split('|')]
                rows.append([link([ln._replace(text=c)]) for c in cells])
            if not rows:
                raise ReportError(line.path, line.no, 'a table needs a header row of | cells '
                                                      'above its |---| line')
            title = link([caption._replace(text=caption.text[len('Table: '):])]) if caption else ''
            out.append(('table', title, rows[0], rows[1:]))
            caption = None
        elif text.startswith('>'):
            body = [ln._replace(text=re.sub(r'^> ?', '', ln.text)) for ln in chunk]
            kind = re.fullmatch(r'\[!(\w+)\]', body[0].text.strip())
            if kind and kind[1].upper() not in NOTES:
                raise ReportError(line.path, line.no, f'box [!{kind[1]}] is not one of '
                                                      '[!NOTE], [!EXAMPLE], [!WARNING]')
            content = body[1:] if kind else body
            out.append(('note', NOTES[kind[1].upper()] if kind else 'Note',
                        link(content) if content else ''))
        elif re.match(r'(-|\d+\.) ', text):
            raw = _items(chunk)
            items = [link(it.lines) if it.nested is None
                     else (link(it.lines), (it.nested[0], [link(s) for s in it.nested[1]]))
                     for it in raw]
            out.append(('ul' if text.startswith('-') else 'ol', items,
                        [it.lines[0] for it in raw]))
        else:
            out.append(('p', link(chunk)))
    if caption:
        raise ReportError(caption.path, caption.no, f'"{caption.text}" has no table after it; '
                                                    'put the | rows on the next lines')
    return out


def _glossary(where: Line, intro: list[Block]) -> list[Block]:
    lists = [b for b in intro if b[0] == 'ul']
    if len(lists) != 1 or len(intro) != 1:
        raise ReportError(where.path, where.no, 'Glossary holds one - list of '
                                                '**term** — definition items and nothing else')
    terms = []
    for item, at in zip(lists[0][1], lists[0][2]):
        m = TERM.fullmatch(item if isinstance(item, str) else item[0])
        if not m:
            raise ReportError(at.path, at.no, f'glossary item {item!r} is not '
                                              '**term** — definition')
        terms.append((m[1], m[2]))
    return [('glossary', terms)]


def parse(path: Path) -> Report:
    '''
    read one report file, and the files it includes, into a Report.

    Parameters
    ----------
    path : Path
        the report's main file.

    Returns
    -------
    Report
        the meta and the numbered parts, every link resolved.

    Notes
    -----
    raises ReportError naming the file and line of the first fault: an empty report, a
    References or Glossary with ## sections, References with no numbered list, and every fault
    the steps it calls raise.
    '''
    path = Path(path).resolve()
    text = path.read_text()
    meta, start = front_matter(path, text)
    body = [Line(t, path, i) for i, t in enumerate(text.splitlines()[start:], start + 1)]
    raw = split_parts(expand(body, (path,)))
    if not raw:
        raise ReportError(path, start + 1, 'the report has no # chapter')
    numbers = number(raw)

    targets = link_targets(raw, numbers)

    parts = []
    for part, (num, nums) in zip(raw, numbers):
        if part.kind in ('references', 'glossary') and part.sections:
            first = part.sections[0].line
            raise ReportError(first.path, first.no, f'{part.title} takes no ## sections')
        head = blocks(part.intro, targets)
        if part.kind == 'references' and not any(b[0] == 'ol' for b in head):
            raise ReportError(part.line.path, part.line.no, 'References holds one numbered list')
        if part.kind == 'glossary':
            head = _glossary(part.line, head)
        secs = [Section(s.level, n, s.title, slug(s.title), anchor(n), blocks(s.lines, targets))
                for s, n in zip(part.sections, nums)]
        parts.append(Part(part.kind, num, part.title, slug(part.name), anchor(num), head, secs))
    return Report(meta, parts, path)


def main(argv: list[str] | None = None) -> int:
    '''
    preflight, parse, render, and print the page count.

    Parameters
    ----------
    argv : list of str, optional
        the arguments after the program name; None reads sys.argv.

    Returns
    -------
    int
        0 on success; 1 with one line on stderr naming the fault.
    '''
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import theme

    ap = argparse.ArgumentParser(prog='report.py', description=__doc__.split('\n\n')[0])
    ap.add_argument('report', nargs='?', type=Path, help='the report .md file')
    ap.add_argument('--out', type=Path, help='output path without extension')
    ap.add_argument('--check', action='store_true', help='only confirm chrome and pdftotext')
    args = ap.parse_args(argv)
    try:
        chrome = theme.preflight()
        if args.check:
            print(f'chrome: {chrome}\npdftotext: found')
            return 0
        if not args.report:
            ap.error('name the report .md file')
        report = parse(args.report)
        out = (args.out or report.source.with_suffix('')).resolve()
        pages = theme.build(report, out)
    except (ReportError, theme.ToolMissing, theme.RenderError) as e:
        print(f'report.py: {e}', file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f'report.py: no such file: {e.filename}', file=sys.stderr)
        return 1
    print(f'{out.name}.pdf: {pages} pages, and {out.name}.html')
    return 0


if __name__ == '__main__':
    sys.exit(main())
