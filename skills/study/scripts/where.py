#!/usr/bin/env python3
'''
where.py finds W, the folder that holds one scope's map files and saved cards, makes it, and
keeps it out of git. It needs only the Python standard library, so it runs before uv is
installed and from the scripts that Cowork copies to the Mac.

Commands
--------
    where.py SCOPE [--files]
                         SCOPE is a folder, a file, or file:Symbol, relative to the working
                         folder or absolute. The command makes W, prints one JSON line (see
                         Output) and exits 0. A second run changes nothing. It exits 2 with
                         `where:` and the reason on one stderr line, and prints nothing on stdout,
                         when the scope has no W. With --files it also lists the files an outline
                         of the scope reads.

Output
------
    {"w": str, "top": str, "scope": str, "symbol": str, "is_file": bool, "git": bool,
     "url": str, "files"?: [str]}

    w is <top>/.study/<name>, where name is w_name(scope, symbol). top is the repository's work
    tree when a .git file or folder lies at or above the scope, and otherwise the scope's own
    folder: the scope itself, or the folder that holds a file scope. scope is the path relative
    to top, '.' for top itself. git says which of the two top is. url is the file URL of
    <w>/map.html. files are absolute and sorted, each a regular file that exists (never a
    folder, a symlink or a fifo), and none lies under a .study folder. A file scope lists
    itself alone, even when git ignores it, because the scope names it.

Rules
-----
    Inside git, top comes from git, and any git failure is a refusal: git missing, a broken
    .git, or a repository git will not open. Outside git, git never runs. W is never in the
    home folder itself and never at the filesystem root. A scope inside a .study folder is
    refused, and so is a scope typed in another case or Unicode form than the disk spells it,
    naming the disk's spelling.

    W is kept out of git by <top>/.study/.gitignore, which holds `*` and so ignores everything
    in .study, itself included. git reads it in the main checkout and in every linked worktree,
    and no path into .git is needed. A .study/.gitignore that is already there is left as it
    is. In git, a .study that git tracks, or a W that git does not ignore, is refused.

    Cowork copies the scripts to <folder>/.study/.skill/scripts on the Mac. When where.py runs
    from a folder so placed, it also writes that .study's .gitignore, so the copy stays out of
    git when the scope is a subfolder and its own .study lies deeper.
'''

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import stat
import subprocess
import sys
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

STUDY       = '.study'
IGNORE      = b'*\n'
NOT_IGNORED = 1
NAME_LIMIT, NAME_KEPT, HASH_HEX = 200, 150, 12


class ScopeError(Exception):
    '''a scope that has no W. The message names the path and the reason.'''


class GitError(ScopeError):
    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Where:
    w: Path
    top: Path
    scope: str
    symbol: str
    is_file: bool
    git: bool
    url: str


@functools.cache
def repo_vars() -> frozenset[str]:
    try:
        out = subprocess.run(['git', 'rev-parse', '--local-env-vars'], capture_output=True,
                             check=True)
    except OSError as e:
        raise ScopeError(f'git rev-parse: {e.strerror}') from None
    except subprocess.CalledProcessError as e:
        raise ScopeError(f"git rev-parse: {e.stderr.decode(errors='replace').strip()}") from None
    return frozenset(os.fsdecode(out.stdout).split())


def git(*args: str, cwd: Path, literal: bool = True) -> str:
    '''
    git runs without the variables of the caller's environment that repo_vars lists, so the
    repository is always the one git finds from cwd. It also runs without every GIT_ variable
    whose name ends in _PATHSPECS. With --literal-pathspecs, GIT_ICASE_PATHSPECS and
    GIT_GLOB_PATHSPECS make git fail, and GIT_LITERAL_PATHSPECS adds nothing. literal=False
    leaves --literal-pathspecs out, for a command that refuses it, as check-ignore does.
    '''
    env = {k: v for k, v in os.environ.items()
           if k not in repo_vars() and not (k.startswith('GIT_') and k.endswith('_PATHSPECS'))}
    try:
        out = subprocess.run(['git', *(['--literal-pathspecs'] if literal else []), *args],
                             cwd=cwd, env=env, capture_output=True, check=False)
    except OSError as e:
        raise ScopeError(f'{cwd}: git {args[0]}: {e.strerror}') from None
    if out.returncode != 0:
        raise GitError(f"{cwd}: git {args[0]}: {out.stderr.decode(errors='replace').strip()}",
                       out.returncode)
    return os.fsdecode(out.stdout)


def split_scope(arg: str) -> tuple[str, str, Path, bool]:
    '''
    Each path is checked with one os.stat and never with a pathlib yes-or-no check, which from
    Python 3.14 returns False on any error, including a folder that cannot be entered.
    '''
    path, symbol, mode = arg, '', None
    head, sep, tail = arg.rpartition(':')
    try:
        if sep and tail:
            try:
                st = os.stat(head)
            except (FileNotFoundError, NotADirectoryError):
                st = None
            if st is not None and stat.S_ISREG(st.st_mode):
                path, symbol, mode = head, tail, st.st_mode
        if mode is None:
            try:
                mode = os.stat(path).st_mode
            except (FileNotFoundError, NotADirectoryError):
                raise ScopeError(f'{path}: no such file or folder') from None
        p = Path(path).resolve(strict=True)
    except OSError as e:
        raise ScopeError(f'{e.filename or path}: {e.strerror}') from None
    return path, symbol, p, stat.S_ISDIR(mode)


def work_tree(path: str, p: Path, folder: bool) -> tuple[Path, str]:
    top = Path(git('rev-parse', '--show-toplevel', cwd=p if folder else p.parent)
               .removesuffix('\n')).resolve()
    if not p.is_relative_to(top):
        raise ScopeError(f'{path}: resolves to {p}, not under the work tree git reports, {top}')
    return top, p.relative_to(top).as_posix()


def git_dir_above(folder: Path) -> Path | None:
    '''
    git exits 128 both outside a repository and for a broken .git, so this, and never a git
    error, decides whether a scope is inside git.
    '''
    for d in (folder, *folder.parents):
        try:
            os.lstat(d / '.git')
            return d
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError as e:
            raise ScopeError(f'{d}: {e.strerror}; cannot tell whether it is in git') from None
    return None


def disk_spelling(p: Path) -> str:
    '''
    On the case-insensitive disk of a Mac, p resolved keeps the case typed, so without this one
    folder would have one W per spelling.
    '''
    cur, wrong = Path(p.anchor), False
    for part in p.parts[1:]:
        try:
            names = os.listdir(cur)
        except OSError:
            names = [part]
        if part not in names:
            want = unicodedata.normalize('NFC', part).casefold()
            for n in names:
                if (unicodedata.normalize('NFC', n).casefold() == want
                        and os.path.samefile(cur / n, cur / part)):
                    part, wrong = n, True
                    break
        cur = cur / part
    return str(cur) if wrong else ''


def w_name(rel: str, symbol: str) -> str:
    def enc(s: str) -> str:
        return s.replace('%', '%25').replace('/', '%2F').replace('@', '%40')

    name = enc(rel)
    if name.startswith('.'):
        name = '%2E' + name[1:]
    if symbol:
        name += '@' + enc(symbol)
    raw = name.encode()
    if len(raw) > NAME_LIMIT:
        name = (raw[:NAME_KEPT].decode(errors='ignore') + '~'
                + hashlib.sha256(raw).hexdigest()[:HASH_HEX])
    return name


def locate(arg: str, home: Path | None = None) -> Where:
    home = (home or Path.home()).resolve()
    path, symbol, p, folder = split_scope(arg)
    if spelled := disk_spelling(p):
        raise ScopeError(f'{path}: the disk spells it {spelled}; type it that way')
    if STUDY in p.parts:
        raise ScopeError(f'{path}: lies inside a {STUDY} folder, which holds maps and not notes')
    base = p if folder else p.parent
    in_git = git_dir_above(base) is not None
    if in_git:
        top, rel = work_tree(path, p, folder)
    else:
        top, rel = base, '.' if folder else p.name
    if top == home:
        raise ScopeError(f'{path}: W would be in the home folder {top}; map a folder inside it')
    if top == Path(top.anchor):
        raise ScopeError(f'{path}: W would be at the filesystem root {top}; map a folder '
                         'inside it')
    w = top / STUDY / w_name(rel, symbol)
    return Where(w, top, rel, symbol, not folder, in_git, (w / 'map.html').as_uri())


def folder_at(p: Path) -> None:
    try:
        os.mkdir(p)
    except FileExistsError:
        pass
    if not stat.S_ISDIR(os.lstat(p).st_mode):
        raise ScopeError(f'{p}: not a folder (a symlink or a file), so W cannot lie in it')


def ignore_study(study: Path) -> None:
    try:
        fd = os.open(study / '.gitignore', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError:
        return
    with os.fdopen(fd, 'wb') as fh:
        fh.write(IGNORE)


def ensure(where: Where) -> None:
    study = where.top / STUDY
    try:
        if where.git and (held := git('ls-files', '-z', '--', STUDY, cwd=where.top)):
            raise ScopeError(f"{study}: git tracks {held.split(chr(0))[0]}; W would be tracked")
        folder_at(study)
        ignore_study(study)
        if where.git:
            probe = (where.w / 'map.html').relative_to(where.top).as_posix()
            try:
                git('check-ignore', '-q', '--', probe, cwd=where.top, literal=False)
            except GitError as e:
                if e.code != NOT_IGNORED:
                    raise
                raise ScopeError(f'{where.top / probe}: git does not report it as ignored; '
                                 f'{study / ".gitignore"} must hold `*`') from None
        folder_at(where.w)
    except OSError as e:
        raise ScopeError(f'{e.filename or study}: {e.strerror}') from None


def ensure_copy(script: Path) -> None:
    scripts = script.resolve().parent
    if (scripts.name, scripts.parent.name, scripts.parent.parent.name) != ('scripts', '.skill',
                                                                            STUDY):
        return
    try:
        ignore_study(scripts.parent.parent)
    except OSError as e:
        raise ScopeError(f'{e.filename or scripts.parent.parent}: {e.strerror}') from None


def regular(p: Path) -> bool:
    try:
        return stat.S_ISREG(os.lstat(p).st_mode)
    except OSError:
        return False


def note_files(where: Where) -> list[str]:
    if where.is_file:
        listed = [where.top / where.scope]
    elif where.git:
        listed = [where.top / f for f in git('ls-files', '--cached', '--others',
                                             '--exclude-standard', '-z', '--', where.scope,
                                             cwd=where.top).split('\0')
                  if f and STUDY not in f.split('/')]
    else:
        listed = []
        for d, dirs, names in os.walk(where.top):
            dirs[:] = [n for n in dirs if n not in (STUDY, '.git')]
            listed += [Path(d) / n for n in names if n != '.git']
    return sorted({str(p) for p in listed if regular(p)})


def main(argv: list[str], home: Path | None = None) -> int:
    ap = argparse.ArgumentParser(prog='where.py', description="W, the folder for one scope's "
                                 'map and cards, made and kept out of git')
    ap.add_argument('scope', help='folder, file, or file:Symbol')
    ap.add_argument('--files', action='store_true', help='also list the files to outline')
    args = ap.parse_args(argv)
    try:
        ensure_copy(Path(__file__))
        where = locate(args.scope, home)
        ensure(where)
        record = {k: str(v) if isinstance(v, Path) else v for k, v in asdict(where).items()}
        if args.files:
            record['files'] = note_files(where)
    except ScopeError as e:
        print('where: ' + str(e).replace('\n', ' '), file=sys.stderr)
        return 2
    print(json.dumps(record))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
