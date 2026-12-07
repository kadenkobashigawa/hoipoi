#!/usr/bin/env python3
'''
sweep — one pass over a git project's leftovers. a proven leftover moves into the bin, anything
not proven stays where it is with the rule that kept it, and bin batches past 30 days are deleted.

Commands
--------
    sweep [--in PATH] [--out FILE]
                         move every proven leftover under PATH, in any worktree of the repository,
                         or in the whole repository by default, into the bin; a whole-repository
                         sweep also bins merged branches and prunes records of vanished worktrees;
                         print what moved, what stayed, and what may be clutter with its age
    toss <path>...       move the named paths into the bin; refuse a path git tracks or that holds
                         git's own files, a path outside the repository, and a denied name
    empty [--days N]     delete bin batches older than N days (default 30)
    bin                  list what the bin holds for this project
    restore <id>         move one binned item back where it was, or recreate a deleted branch
'''

from __future__ import annotations

import datetime as dt
import filecmp
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple



BIN    = Path(os.environ.get('SWEEP_BIN', Path.home() / '.sweep'))
DAYS   = 30
TAG    = b'Signature: 8a477f597d28d172789f06886806bc55'
TWIN   = re.compile(r'^(?P<stem>.+) 2(?P<ext>\.[^/]*)?$')
RECENT = 5 * 86400
STALE  = 86400
SECRET = 'holds a name your settings deny reading, or cannot be read'
JUNK   = ('.DS_Store', '*.swp', '*.swo', '*~', 'Thumbs.db')
BUILD  = ('dist', 'build', '*.egg-info', 'htmlcov', '.coverage', '.coverage.*', '.tox', '.nox',
          'node_modules', '.next', '.turbo')


class Bin(NamedTuple):
    label: str


class Keep(NamedTuple):
    label: str


class Row(NamedTuple):
    qid:  str
    when: str
    kind: str
    src:  str
    dst:  str


def run(*argv: str, cwd: Path | None = None,
        stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=cwd, input=stdin, capture_output=True, text=True)


def common_dir() -> Path:
    out = run('git', 'rev-parse', '--path-format=absolute', '--git-common-dir')
    if out.returncode:
        raise SystemExit('sweep: not inside a git repository')
    return Path(out.stdout.strip())


def main_root() -> Path:
    return common_dir().parent


def tops(root: Path) -> set[Path]:
    return {root.resolve()} | {Path(w['path']).resolve() for w in worktree_list(root)}


def toplevel(folder: Path) -> Path | None:
    found = run('git', '-C', str(folder), 'rev-parse', '--show-toplevel')
    return Path(found.stdout.strip()).resolve() if not found.returncode else None


def within(rel: str, scope: str) -> bool:
    return not scope or rel == scope or rel.startswith(scope + '/')


def named(name: str, globs: tuple[str, ...] | list[str]) -> bool:
    return any(fnmatch.fnmatch(name, g) for g in globs)


def scope_of(root: Path, argv: list[str]) -> tuple[Path, str]:
    if '--in' not in argv:
        return root, ''
    target = Path(argv[argv.index('--in') + 1]).expanduser().resolve()
    folder = next((p for p in (target, *target.parents) if p.is_dir()), target)
    top    = toplevel(folder)
    if top not in tops(root):
        raise SystemExit(f'sweep: {target} is outside {root} and its worktrees')
    rel = target.relative_to(top)
    return root if top == root.resolve() else top, '' if rel == Path('.') else str(rel)


def walk_or_raise(folder: Path):
    def fail(err: OSError) -> None:
        raise err
    return os.walk(folder, onerror=fail)


def deny_patterns(root: Path) -> list[str]:
    project  = [root / '.claude' / 'settings.json', root / '.claude' / 'settings.local.json']
    patterns = []
    for f in [Path.home() / '.claude' / 'settings.json', *(f for f in project if f.exists())]:
        try:
            deny = json.loads(f.read_text()).get('permissions', {}).get('deny', [])
        except (OSError, ValueError) as exc:
            raise SystemExit(f'sweep: cannot read the deny list in {f}: {exc}') from exc
        for rule in deny:
            m = re.fullmatch(r'Read\((.+)\)', rule)
            if m:
                patterns.append(re.sub(r'^(\./|\*\*/|~/)', '', m[1]).split('/')[-1])
    return sorted({p for p in patterns if p and p != '**'})


def secret_or_unreadable(path: Path, patterns: list[str]) -> bool:
    if any(fnmatch.fnmatch(path.name, p) for p in patterns):
        return True
    if path.is_dir() and not path.is_symlink():
        try:
            for _top, dirs, files in walk_or_raise(path):
                if any(fnmatch.fnmatch(n, p) for n in dirs + files for p in patterns):
                    return True
        except OSError:
            return True
    return False


def is_cache(path: Path) -> bool:
    if path.is_symlink() or not path.is_dir():
        return False
    try:
        with open(path / 'CACHEDIR.TAG', 'rb') as f:
            if f.read(len(TAG)) == TAG:
                return True
    except OSError:
        pass
    if path.name != '__pycache__':
        return False
    try:
        found = list(os.scandir(path))
    except OSError:
        return False
    return bool(found) and all(e.is_file(follow_symlinks=False) and e.name.endswith('.pyc')
                               for e in found)


def same(a: Path, b: Path) -> bool:
    def listing(top_dir: Path) -> tuple[set[str], dict[str, Path], bool]:
        folders, files, links = set(), {}, False
        for top, dirs, names in walk_or_raise(top_dir):
            for n in dirs + names:
                p   = Path(top) / n
                rel = str(p.relative_to(top_dir))
                if p.is_symlink():
                    links = True
                elif p.is_file():
                    files[rel] = p
                else:
                    folders.add(rel)
        return folders, files, links

    try:
        if a.is_symlink() or b.is_symlink():
            return False
        if a.is_file() and b.is_file():
            return filecmp.cmp(a, b, shallow=False)
        if not (a.is_dir() and b.is_dir()):
            return False
        (lfolders, lfiles, llinks), (rfolders, rfiles, rlinks) = listing(a), listing(b)
        return (not llinks and not rlinks and lfolders == rfolders
                and lfiles.keys() == rfiles.keys()
                and all(filecmp.cmp(lfiles[k], rfiles[k], shallow=False) for k in lfiles))
    except OSError:
        return False


def untracked(root: Path) -> dict[str, bool]:
    out = run('git', '-C', str(root), 'status', '--porcelain=v1', '-z', '--ignored',
              '--untracked-files=normal')
    if out.returncode:
        raise SystemExit(f'sweep: git status failed: {out.stderr.strip()}')
    found = {e[3:].rstrip('/'): e[:2] == '!!' for e in out.stdout.split('\0')
             if len(e) > 3 and e[:2] in ('??', '!!')}
    return dict(sorted(found.items()))


def junk(root: Path) -> list[str]:
    out = run('git', '-C', str(root), 'ls-files', '--others', '-z', '--',
              *(f':(glob)**/{g}' for g in JUNK))
    if out.returncode:
        raise SystemExit(f'sweep: git ls-files failed: {out.stderr.strip()}')
    return sorted(e for e in out.stdout.split('\0') if e)


def path_verdict(root: Path, rel: str, patterns: list[str], ignored: bool = False) -> Bin | Keep:
    path = root / rel
    kind, why, original = '', 'not proven a leftover', None
    if is_cache(path):
        kind = 'cache'
    elif ignored and named(path.name, BUILD):
        kind = 'build'
    elif named(path.name, JUNK) and not path.is_dir():
        kind = 'junk'
    elif twin := TWIN.match(path.name):
        original = path.with_name(twin['stem'] + (twin['ext'] or ''))
        identical = original.exists() and not original.is_symlink() and same(path, original)
        kind, why = ('twin', '') if identical else ('', 'an iCloud twin with no identical original')
    if kind and (secret_or_unreadable(path, patterns) or original and secret_or_unreadable(original, patterns)):
        return Keep(SECRET)
    return Bin(kind) if kind else Keep(why)


def worktree_list(root: Path) -> list[dict]:
    out = run('git', '-C', str(root), 'worktree', 'list', '--porcelain')
    if out.returncode:
        raise SystemExit(f'sweep: git worktree list failed: {out.stderr.strip()}')
    items = []
    for block in out.stdout.strip().split('\n\n'):
        lines = block.splitlines()
        if not lines or not lines[0].startswith('worktree '):
            continue
        items.append({'path': lines[0][9:],
                      'head': next((ln[5:] for ln in lines if ln.startswith('HEAD ')), ''),
                      'locked': any(ln.startswith('locked') for ln in lines),
                      'prunable': any(ln.startswith('prunable') for ln in lines)})
    return [w for w in items if Path(w['path']) != root]


def mention(path: str) -> re.Pattern[str]:
    return re.compile(re.escape(path) + r'(?=$|[/\s"\'])')


def busy(paths: list[str]) -> dict[str, list[int]] | None:
    try:
        ps = run('ps', '-axo', 'pid=,command=')
        lsof = run('lsof', '-a', '-d', 'cwd', '-F', 'pn')
    except OSError:
        return None
    if ps.returncode or lsof.returncode or not lsof.stdout:
        return None
    cmds = {}
    for line in ps.stdout.splitlines():
        pid, _, cmd = line.strip().partition(' ')
        if pid.isdigit() and int(pid) != os.getpid():
            cmds[int(pid)] = cmd
    cwds, pid = {}, None
    for line in lsof.stdout.splitlines():
        if line.startswith('p'):
            pid = int(line[1:])
        elif line.startswith('n') and pid is not None:
            cwds[pid] = line[1:]
    found = {}
    for p in paths:
        named = mention(p)
        found[p] = sorted(q for q, cmd in cmds.items() if named.search(cmd)
                          or cwds.get(q) == p or cwds.get(q, '').startswith(p + '/'))
    return found


def chatted(paths: list[str]) -> set[str] | None:
    since, found = time.time() - RECENT, set()
    for log in (Path.home() / '.claude' / 'projects').glob('**/*.jsonl'):
        try:
            if log.stat().st_mtime < since:
                continue
            text = log.read_text(errors='replace')
        except OSError:
            return None
        found |= {p for p in paths if mention(p).search(text)}
    return found


def hidden_from_status(ls_files_v_tag: str) -> bool:
    return ls_files_v_tag == 'S' or ls_files_v_tag.islower()


def unclean(path: str) -> str:
    st = run('git', '--no-optional-locks', '-C', path, 'status', '--porcelain=v1',
             '--untracked-files=no', '--ignore-submodules=none')
    if st.returncode:
        return 'git status failed'
    if st.stdout.strip():
        return 'uncommitted edits'
    lv = run('git', '-C', path, 'ls-files', '-v')
    if lv.returncode:
        return 'git ls-files failed'
    if any(hidden_from_status(ln[:1]) for ln in lv.stdout.splitlines()):
        return 'edits git is told not to look at'
    tracked = set(run('git', '-C', path, 'ls-files', '-z').stdout.split('\0'))
    try:
        for top, dirs, files in walk_or_raise(Path(path)):
            rel = os.path.relpath(top, path)
            pre = '' if rel == '.' else rel + '/'
            if not pre:
                dirs[:] = [d for d in dirs if d != '.git']
                files = [f for f in files if f != '.git']
            dirs[:] = [d for d in dirs if not is_cache(Path(top) / d)]
            links = [d for d in dirs if os.path.islink(os.path.join(top, d))]
            if any(pre + n not in tracked for n in files + links):
                return 'files git does not track'
    except OSError:
        return 'a folder that cannot be read'
    return ''


def lost_commits(root: Path, path: str) -> str:
    history = run('git', '-C', path, 'log', '-g', '--format=%H', 'HEAD')
    own = run('git', '-C', path, 'for-each-ref', '--format=%(objectname)', 'refs/worktree',
              'refs/bisect', 'refs/rewritten')
    if history.returncode or own.returncode:
        return 'its history cannot be read'
    commits = sorted(set(history.stdout.split() + own.stdout.split()))
    if not commits:
        return ''
    out = run('git', '-C', str(root), 'rev-list', '--stdin', '--not', '--branches', '--tags',
              '--remotes', stdin='\n'.join(commits) + '\n')
    if out.returncode:
        return 'its history cannot be checked'
    left = out.stdout.split()
    return f'{len(left)} commit(s) no branch, tag or remote holds' if left else ''


def worktree_verdict(root: Path, w: dict, users: dict[str, list[int]] | None,
                     chats: set[str] | None, patterns: list[str]) -> Bin | Keep:
    path = w['path']
    if w['prunable'] or not Path(path).exists():
        return Keep('missing on disk; git prunes its records')
    if '/.claude/worktrees/' in path + '/':
        return Keep('Claude Code removes its own worktrees')
    if w['locked']:
        return Keep('locked')
    if users is None:
        return Keep('processes could not be listed')
    if users.get(path):
        return Keep(f"in use by pid {', '.join(map(str, users[path]))}")
    if chats is None:
        return Keep('sessions could not be read')
    if path in chats:
        return Keep('a session worked in it within 5 days')
    why = unclean(path)
    if why:
        return Keep(why)
    ref    = trunk(root)
    merged = ref and w['head'] and run('git', '-C', str(root), 'merge-base', '--is-ancestor',
                                       w['head'], ref).returncode == 0
    if not merged:
        return Keep('its HEAD is not on main')
    why = lost_commits(root, path)
    if why:
        return Keep(why)
    return Keep(SECRET) if secret_or_unreadable(Path(path), patterns) else Bin('worktree')


def trunk(root: Path) -> str | None:
    found = [r for r in ('refs/heads/main', 'refs/heads/master')
             if not run('git', '-C', str(root), 'rev-parse', '--verify', '--quiet', r).returncode]
    return found[0] if found else None


def at_risk(root: Path) -> list[tuple[str, str, int]]:
    refs = run('git', '-C', str(root), 'for-each-ref', '--format=%(refname:short)\t%(upstream)\t'
               '%(upstream:track)\t%(committerdate:unix)', 'refs/heads').stdout.splitlines()
    ref = trunk(root)
    merged = set(run('git', '-C', str(root), 'branch', '--format=%(refname:short)', '--merged',
                     ref).stdout.split()) if ref else set()
    out = []
    for line in refs:
        name, upstream, track, when = (line.split('\t') + ['', '', ''])[:4]
        if 'ahead' in track:
            out.append((f'{track.strip("[]")} of its upstream: commits not pushed', name,
                        int(when or 0)))
        elif not upstream and name not in merged:
            out.append(('branch with no upstream, not merged into main: commits only here', name,
                        int(when or 0)))
    return out


def finished(root: Path) -> dict[str, str]:
    ref = trunk(root)
    if not ref:
        return {}
    out = run('git', '-C', str(root), 'for-each-ref', f'--merged={ref}',
              '--format=%(refname:lstrip=2)\t%(objectname)\t%(worktreepath)', 'refs/heads')
    if out.returncode:
        return {}
    rows = [(line.split('\t') + ['', ''])[:3] for line in out.stdout.splitlines()]
    return {name: sha for name, sha, where in rows if not where and name not in ('main', 'master')}


def prune(root: Path) -> list[str]:
    before = {w['path'] for w in worktree_list(root)}
    if run('git', '-C', str(root), 'worktree', 'prune').returncode:
        return []
    return sorted(before - {w['path'] for w in worktree_list(root)})


def stale_runs(runs: Path) -> list[str]:
    cutoff = time.time() - STALE
    try:
        found = list(os.scandir(runs))
    except OSError:
        return []
    return sorted(e.path for e in found if e.is_dir(follow_symlinks=False)
                  and e.stat(follow_symlinks=False).st_mtime < cutoff)


def age(path: Path, patterns: list[str]) -> int | None:
    if secret_or_unreadable(path, patterns):
        return None
    try:
        newest = path.lstat().st_mtime
        if path.is_dir() and not path.is_symlink():
            for top, dirs, files in walk_or_raise(path):
                newest = max([newest, *(os.lstat(os.path.join(top, n)).st_mtime
                                        for n in dirs + files)])
    except OSError:
        return None
    return int((time.time() - newest) // 86400)


def stashes(root: Path) -> list[tuple[int, str]]:
    out = run('git', '-C', str(root), 'stash', 'list', '--format=%ct%x09%gd: %gs')
    if out.returncode:
        return []
    return [(int(when), what) for when, _, what in (ln.partition('\t')
                                                     for ln in out.stdout.splitlines())]


def stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H%M%SZ')


def home(root: Path) -> Path:
    return BIN / root.name


def entries(root: Path) -> list[Row]:
    m = home(root) / 'manifest.tsv'
    return [Row(*r.split('\t')) for r in m.read_text().splitlines() if r] if m.exists() else []


def put(root: Path, batch: Path, kind: str, src: Path) -> str:
    '''a worktree is locked before it moves, so git keeps its records while it sits in the bin.'''
    inside = root in src.parents
    dst    = batch / ('repo' / src.relative_to(root) if inside
                      else Path('outside') / str(src).lstrip('/'))
    qid    = hashlib.sha1(str(dst).encode()).hexdigest()[:7]
    if kind == 'worktree':
        lock = run('git', '-C', str(root), 'worktree', 'lock', '--reason',
                   f'in the sweep bin as {qid}', str(src))
        if lock.returncode:
            raise OSError(f'git worktree lock failed: {lock.stderr.strip()}')
    try:
        record(root, qid, batch, kind, str(src), dst)
        shutil.move(str(src), str(dst))
    except OSError:
        if kind == 'worktree':
            run('git', '-C', str(root), 'worktree', 'unlock', str(src))
        raise
    return qid


def drop(root: Path, batch: Path, name: str, sha: str) -> str:
    '''the tip lives on as an empty file named for it, so emptying the bin ends its restore.'''
    dst = batch / 'branch' / name / sha
    qid = hashlib.sha1(str(dst).encode()).hexdigest()[:7]
    record(root, qid, batch, 'branch', name, dst)
    dst.touch()
    gone = run('git', '-C', str(root), 'branch', '-D', name)
    if gone.returncode:
        dst.unlink()
        raise OSError(f'git branch -D failed: {gone.stderr.strip()}')
    return qid


def record(root: Path, qid: str, batch: Path, kind: str, src: str, dst: Path) -> None:
    home(root).mkdir(parents=True, exist_ok=True)
    with (home(root) / 'manifest.tsv').open('a') as f:
        f.write(f'{qid}\t{batch.name}\t{kind}\t{src}\t{dst}\n')
    dst.parent.mkdir(parents=True, exist_ok=True)


def human(n: float) -> str:
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if n < 1024 or unit == 'TB':
            return f'{n:.0f} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1024
    return str(n)


def cmd_sweep(argv: list[str]) -> int:
    root           = main_root()
    top, scope     = scope_of(root, argv)
    whole          = top == root and not scope
    patterns       = deny_patterns(root)
    before         = shutil.disk_usage(root).free
    batch          = home(root) / stamp()
    binned, stayed = [], []
    found          = {rel: ig for rel, ig in untracked(top).items() if within(rel, scope)}
    verdicts       = {rel: path_verdict(top, rel, patterns, ig) for rel, ig in found.items()}
    gone           = [rel for rel, v in verdicts.items() if isinstance(v, Bin)]
    for rel in junk(top):
        if within(rel, scope) and rel not in verdicts and not any(rel.startswith(g + '/')
                                                                  for g in gone):
            verdicts[rel] = path_verdict(top, rel, patterns)
    for rel, v in verdicts.items():
        (binned if isinstance(v, Bin) else stayed).append((v.label, rel))
    pruned  = prune(root) if whole else []
    trees   = worktree_list(root) if whole else []
    users   = busy([w['path'] for w in trees])
    chats   = chatted([w['path'] for w in trees]) if trees else set()
    for w in trees:
        v = worktree_verdict(root, w, users, chats, patterns)
        if isinstance(v, Bin):
            binned.append((v.label, w['path']))
        else:
            stayed.append((f'worktree: {v.label}', w['path']))
    for d in stale_runs(common_dir() / 'robovac') if whole else []:
        if secret_or_unreadable(Path(d), patterns):
            stayed.append((f'robovac run: {SECRET}', d))
        else:
            binned.append(('robovac', d))
    tips    = finished(root) if whole else {}
    binned += [('branch', name) for name in tips]
    risky   = [r for r in at_risk(root) if r[1] not in tips] if whole else []
    stayed += [(why, name) for why, name, _ in risky]
    moved = []
    for kind, target in binned:
        src = Path(target) if kind in ('worktree', 'robovac') else top / target
        try:
            if kind == 'branch':
                moved.append((drop(root, batch, target, tips[target]), kind, target))
            else:
                moved.append((put(root, batch, kind, src), kind, target))
        except OSError as exc:
            stayed.append((f'could not move: {exc}', target))
    reasons = {}
    for why, target in stayed:
        reasons.setdefault(why, []).append(target)
    now     = time.time()
    clutter = [(age(top / rel, patterns), rel) for rel, v in verdicts.items()
               if isinstance(v, Keep) and rel in found]
    clutter += [(int((now - when) // 86400), f'branch {name}: {why}') for why, name, when in risky]
    clutter += [(int((now - when) // 86400), what) for when, what in stashes(root)] if whole else []
    head = [f"sweep of {top / scope if scope else top}, {stamp()}",
            f'free space {human(before)} before, {human(shutil.disk_usage(root).free)} after',
            f'binned {len(moved)} item(s) into {batch}' if moved else 'binned nothing']
    head += [f'  {qid}  {kind:<8}  {target}' for qid, kind, target in moved]
    head += [f'pruned {len(pruned)} worktree record(s) whose folder is gone'] if pruned else []
    head += [f'  {p}' for p in pruned]
    head.append(f'left {len(stayed)} item(s) where they are')
    tail = ['may be clutter, left as it is (days since it last changed; - where the settings '
            'deny reading it)' if clutter else 'may be clutter: nothing']
    tail += [f"  {'-' if days is None else f'{days}d':>6}  {what}" for days, what in clutter]
    full = head + [f'  {why}: {t}' for why, ts in sorted(reasons.items()) for t in ts] + tail
    lines = head + [f'  {len(ts):>4}  {why}'
                    for why, ts in sorted(reasons.items(), key=lambda r: -len(r[1]))] + tail
    if '--out' in argv:
        out = Path(argv[argv.index('--out') + 1]).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text('\n'.join(full) + '\n')
        lines.append(f'full list: {out}')
    print('\n'.join(lines))
    return 0


def cmd_empty(argv: list[str]) -> int:
    root   = main_root()
    days   = float(argv[argv.index('--days') + 1]) if '--days' in argv else DAYS
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    gone   = 0
    for _qid, when, kind, src, dst in entries(root):
        at = dt.datetime.strptime(when, '%Y-%m-%dT%H%M%SZ').replace(tzinfo=dt.timezone.utc)
        if at >= cutoff or not os.path.lexists(dst):
            continue
        p = Path(dst)
        if p.is_dir() and not p.is_symlink():
            shutil.rmtree(p)
        else:
            p.unlink()
        if kind == 'worktree':
            run('git', '-C', str(root), 'worktree', 'unlock', src)
        gone += 1
    for batch in (home(root).glob('*/') if home(root).exists() else []):
        try:
            at = dt.datetime.strptime(batch.name, '%Y-%m-%dT%H%M%SZ')
        except ValueError:
            continue
        if at.replace(tzinfo=dt.timezone.utc) < cutoff:
            shutil.rmtree(batch)
    print(f'emptied {gone} item(s) binned more than {days:g} days ago' if gone else
          f'nothing in the bin is older than {days:g} days')
    return 0


def cmd_bin(_argv: list[str]) -> int:
    rows = [r for r in entries(main_root()) if os.path.lexists(r.dst)]
    for qid, when, kind, src, _dst in rows:
        print(f'{qid}  {when}  {kind:<8}  {src}')
    if not rows:
        print('the bin holds nothing for this project')
    return 0


def cmd_restore(argv: list[str]) -> int:
    root = main_root()
    qid  = argv[0] if argv else ''
    row  = next((r for r in entries(root) if r.qid == qid), None)
    if row is None:
        print(f'no bin entry {qid}')
        return 1
    _qid, _when, kind, src, dst = row
    if not os.path.lexists(dst):
        print(f'{qid}: already restored or emptied')
        return 1
    if kind == 'branch':
        return restore_branch(root, src, Path(dst))
    if os.path.lexists(src):
        print(f'refused: {src} exists again; move it aside first')
        return 1
    Path(src).parent.mkdir(parents=True, exist_ok=True)
    shutil.move(dst, src)
    if kind == 'worktree':
        run('git', '-C', str(root), 'worktree', 'unlock', src)
    print(f'restored {src}')
    return 0


def restore_branch(root: Path, name: str, dst: Path) -> int:
    if not run('git', '-C', str(root), 'rev-parse', '--verify', '--quiet',
               f'refs/heads/{name}').returncode:
        print(f'refused: branch {name} exists again; rename it first')
        return 1
    made = run('git', '-C', str(root), 'branch', name, dst.name)
    if made.returncode:
        print(f'could not recreate branch {name}: {made.stderr.strip()}')
        return 1
    dst.unlink()
    print(f'restored branch {name} at {dst.name}')
    return 0


def refusal(src: Path, roots: set[Path], patterns: list[str]) -> str:
    if not os.path.lexists(src):
        return 'no such path'
    top = toplevel(src if src.is_dir() and not src.is_symlink() else src.parent)
    if top not in roots:
        return 'not in a work tree of this repository'
    rel = src.relative_to(top)
    if src == top or '.git' in rel.parts or secret_or_unreadable(src, ['.git']):
        return "holds git's own files or a worktree, or cannot be read"
    tracked = run('git', '-C', str(top), 'ls-files', '-z', '--', f':(literal){rel}')
    if tracked.returncode or tracked.stdout:
        return 'git tracks it, or files in it'
    if any(named(part, patterns) for part in rel.parts) or secret_or_unreadable(src, patterns):
        return SECRET
    return ''


def cmd_toss(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    root     = main_root()
    patterns = deny_patterns(root)
    roots    = tops(root)
    batch    = home(root) / stamp()
    refused  = 0
    for arg in argv:
        p   = Path(os.path.abspath(os.path.expanduser(arg)))
        src = p.parent.resolve() / p.name
        why = refusal(src, roots, patterns)
        if not why:
            try:
                print(f'  {put(root, batch, "toss", src)}  toss      {src}')
                continue
            except OSError as exc:
                why = f'could not move: {exc}'
        refused += 1
        print(f'refused {arg}: {why}')
    return 1 if refused else 0


def main(argv: list[str]) -> int:
    commands = {'sweep': cmd_sweep, 'toss': cmd_toss, 'empty': cmd_empty, 'bin': cmd_bin,
                'restore': cmd_restore}
    if not argv or argv[0] not in commands:
        print(__doc__)
        return 2
    return commands[argv[0]](argv[1:])


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
