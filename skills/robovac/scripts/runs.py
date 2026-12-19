#!/usr/bin/env python3
'''
runs — when the agent in a robovac session is working, written by Claude Code hooks to one log the
desktop widget reads, so each session's robot sweeps while its agent works and docks when it stops.

Commands
--------
    hook                    read a hook's JSON on stdin and log what it means; installed for
                            UserPromptSubmit, PreToolUse, PostToolUse, PostToolUseFailure,
                            PostToolBatch, PermissionRequest, Elicitation, ElicitationResult,
                            Notification (the three that wait on the person), Stop, StopFailure
                            and SessionEnd. prints nothing and always exits 0, so it never holds
                            up a session.
    say "<line>"            the run's agent says, in one plain line, what the run is doing; the
                            widget shows it when the robot is hovered. run from inside the session.
    drop                    the run's agent ends a pass robovac refused to start, and the session
                            is a robovac session afterwards only if an earlier pass ran in it. run
                            from inside the session.
    live [--json]           the runs going now, oldest first.
    path                    where the log is.
'''

from __future__ import annotations

import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path



LOG                    = Path(os.environ.get('ROBOVAC_RUNS',
                                             Path.home() / '.claude' / 'robovac' / 'runs.jsonl'))
STALE                  = 12 * 3600
ESC                    = '[Request interrupted by user'
KEEP                   = 2000
WAITS                  = ('permission_prompt', 'elicitation_dialog', 'elicitation_url_dialog')
FORGET                 = 7 * 86400
ASKED                  = re.compile(
    r'^\s*(/loop(\s+\d+[smhd])?\s+)?/(hoipoi:)?robovac(?=\s|$)')
DECIDE_RUN_THEMSELVES  = ('UserPromptSubmit', 'Notification', 'Stop', 'StopFailure', 'SessionEnd')
STOP_HOOK_LANDS_WITHIN = 6
TAIL_BYTES             = 256 * 1024
NOTIFIED               = re.compile(r'<task-id>([^<\s]+)</task-id>')

VIA_PROMPT, VIA_SKILL, VIA_AGAIN = 'prompt', 'skill', 'again'
WHY_WAITING, WHY_QUIET           = 'waiting on you', 'went quiet'
WHY_INTERRUPTED, WHY_CLOSED      = 'interrupted', 'session closed'
WHY_REFUSED                      = 'refused'


def events() -> list[dict]:
    if not LOG.exists():
        return []
    out = []
    for line in LOG.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def last_heard(rows: list[dict]) -> dict:
    out = {}
    for row in rows:
        if row.get('why') != WHY_QUIET:
            sid = row.get('session')
            out[sid] = max(out.get(sid, 0), row.get('t', 0))
    return out


@contextlib.contextmanager
def locked():
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG.with_name(LOG.name + '.lock'), 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def append(row: dict) -> None:
    with LOG.open('a') as f:
        f.write(json.dumps(row) + '\n')
    lines = LOG.read_text().splitlines()
    if len(lines) > KEEP * 2:
        trim(lines)


def trim(lines: list[str]) -> None:
    cut, since, rows = len(lines) - KEEP, {}, []
    for n, line in enumerate(lines):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        rows.append(r)
        if r.get('event') == 'start' and r.get('via'):
            since[r.get('session')] = n
        elif r.get('event') == 'end' and r.get('why') == WHY_CLOSED:
            since.pop(r.get('session'), None)
    heard = last_heard(rows)
    first = {s: n for s, n in since.items() if n < cut and heard.get(s, 0) > time.time() - FORGET}
    carried = [line for n, line in enumerate(lines[:cut])
               if any(n >= first[s] for s in first if f'"session": "{s}"' in line)]
    cut_log = LOG.with_name(LOG.name + '.cut')
    cut_log.write_text('\n'.join(carried + lines[cut:]) + '\n')
    os.replace(cut_log, LOG)


def runs(rows: list[dict]) -> dict:
    out = {}
    for row in rows:
        sid = row.get('session')
        if row.get('event') == 'start':
            out[sid] = dict(row, heard=row['t'])
        elif row.get('event') == 'say' and out.get(sid):
            out[sid]['say'] = row['text']
            out[sid]['heard'] = row['t']
        elif row.get('event') == 'work' and out.get(sid):
            out[sid]['heard'] = row['t']
        elif row.get('event') == 'end':
            out[sid] = None
    return out


def doing(rows: list[dict]) -> dict:
    out = {}
    for row in rows:
        event, sid = row.get('event'), row.get('session')
        if event == 'start':
            out[sid] = (True, dict(row.get('tasks') or {}))
        elif event == 'work':
            out[sid] = (bool(row.get('turn')), dict(row.get('tasks') or {}))
        elif event == 'end' and row.get('why') != WHY_WAITING:
            out[sid] = (False, {})
    return out


def live(now: float | None = None) -> list[dict]:
    now   = time.time() if now is None else now
    rows  = events()
    work  = doing(rows)
    going = []
    for r in runs(rows).values():
        if not r or now - r['heard'] >= STALE:
            continue
        turn, tasks = work.get(r['session'], (True, {}))
        if turn and 'shell' not in tasks.values() and ended(r.get('transcript'), r.get('mark', 0),
                                                             now) is not None:
            continue
        going.append(r)
    return sorted(going, key=lambda r: r['t'])


def known(rows: list[dict], sid: str, now: float) -> bool:
    on = before = False
    for row in rows:
        if row.get('session') != sid:
            continue
        if row.get('event') == 'start' and row.get('via') in (VIA_PROMPT, VIA_SKILL):
            on, before = True, on
        elif row.get('event') == 'start' and row.get('via') == VIA_AGAIN:
            on = True
        elif row.get('event') == 'end' and row.get('why') == WHY_REFUSED:
            on = before
        elif row.get('event') == 'end' and row.get('why') == WHY_CLOSED:
            on = before = False
    return on and now - last_heard(rows).get(sid, 0) < FORGET


def digest(args) -> dict:
    if not isinstance(args, dict):
        return {}
    return {k: hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:12]
            for k, v in args.items()}


def launched(payload: dict) -> tuple[str, str] | None:
    out = payload.get('tool_response')
    if isinstance(out, str):
        try:
            out = json.loads(out)
        except ValueError:
            return None
    if not isinstance(out, dict):
        return None
    if out.get('backgroundTaskId'):
        return str(out['backgroundTaskId']), 'shell'
    if out.get('agentId') and (out.get('isAsync') or out.get('status') == 'async_launched'):
        return str(out['agentId']), 'subagent'
    return None


def asks(rows: list[dict], sid: str, tasks: dict) -> list[dict]:
    found = {}
    for row in rows:
        if row.get('session') != sid:
            continue
        if row.get('event') == 'start':
            found = {k: a for k, a in found.items() if a.get('agent') in tasks}
        elif row.get('event') == 'ask' and row.get('id'):
            found[row['id']] = row
        elif row.get('event') == 'answered':
            found.pop(row.get('ask'), None)
    return list(found.values())


def holds(ask: dict, turn: bool, tasks: dict) -> bool:
    if ask.get('kind') != 'tool':
        return True
    background = bool(ask.get('agent')) and ask.get('agent') in tasks
    return not background if turn else background


def answered_by(opened: list[dict], payload: dict, waiting: bool) -> list[dict]:
    name   = payload.get('hook_event_name')
    who    = payload.get('agent_id') or ''
    tool   = payload.get('tool_name') or ''
    result = name in ('PostToolUse', 'PostToolUseFailure')
    given  = digest(payload.get('tool_input')) if result else {}
    out, tool_taken, form_taken = [], False, False
    for ask in opened:
        kind, agent = ask.get('kind'), ask.get('agent')
        if kind == 'tool':
            batch_ended = name == 'PostToolBatch' and agent == who
            own_result  = (result and not tool_taken and agent == who and tool == ask.get('tool')
                           and all(given.get(k) == v for k, v in ask.get('keys', {}).items()))
            tool_taken  = tool_taken or own_result
            if (batch_ended or own_result
                    or (waiting and agent
                        and interrupted(ask.get('transcript'), ask.get('mark', 0)) is not None)):
                out.append(ask)
        elif kind == 'form':
            server      = ask.get('server')
            form_result = name == 'ElicitationResult' and payload.get('mcp_server_name') == server
            tool_result = result and tool.startswith(f'mcp__{server}__')
            if not form_taken and (form_result or tool_result):
                form_taken = True
                out.append(ask)
        elif result or name == 'ElicitationResult' or (name == 'PostToolBatch' and not who):
            out.append(ask)
    return out


def resumes(rows: list[dict], sid: str, who: str, now: float, opened: list[dict]) -> bool:
    ends = [r for r in rows if r.get('session') == sid and r.get('event') == 'end']
    why  = ends[-1].get('why') if ends else None
    if who or why == WHY_INTERRUPTED or not known(rows, sid, now):
        return False
    only_subagent_prompts = all(a.get('kind') == 'tool' and a.get('agent') for a in opened)
    return why != WHY_WAITING or only_subagent_prompts


def going_on(rows: list[dict], sid: str, began: dict) -> dict:
    last = next((r for r in reversed(rows) if r.get('session') == sid
                 and r.get('event') in ('start', 'say')), {})
    line = last.get('text') if last.get('event') == 'say' else last.get('say')
    return dict(began, via=VIA_AGAIN, **({'say': line} if line else {}))


def tail(transcript: str | None, mark: int) -> tuple[list[str], float] | None:
    if not transcript:
        return None
    try:
        with open(transcript, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(mark, f.tell() - TAIL_BYTES))
            text = f.read().decode('utf-8', 'replace')
            written = os.fstat(f.fileno()).st_mtime
    except OSError:
        return None
    return text.splitlines(), written


def stamped(row: dict, written: float) -> float:
    try:
        return dt.datetime.fromisoformat(row['timestamp'].replace('Z', '+00:00')).timestamp()
    except (KeyError, AttributeError, ValueError):
        return written


def interrupted(transcript: str | None, mark: int) -> float | None:
    lines, written = tail(transcript, mark) or ([], 0.0)
    for line in lines:
        if ESC not in line:
            continue
        try:
            row = json.loads(line)
            content = row['message']['content']
        except (ValueError, KeyError, TypeError):
            continue
        parts = [content] if isinstance(content, str) else [
            c.get('text', '') for c in content if isinstance(c, dict)]
        if row.get('type') == 'user' and any(p.startswith(ESC) for p in parts):
            return stamped(row, written)
    return None


def replied(transcript: str | None, mark: int) -> float | None:
    lines, written = tail(transcript, mark) or ([], 0.0)
    for line in reversed(lines):
        if '"assistant"' not in line:
            continue
        try:
            row = json.loads(line)
            stop = row['message'].get('stop_reason')
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if row.get('type') != 'assistant' or row.get('isSidechain'):
            continue
        return stamped(row, written) if stop == 'end_turn' else None
    return None


def ended(transcript: str | None, mark: int, now: float) -> float | None:
    esc = interrupted(transcript, mark)
    if esc is not None:
        return esc
    reply = replied(transcript, mark)
    return reply if reply is not None and now - reply >= STOP_HOOK_LANDS_WITHIN else None


def turn_ended(name: str | None, since: dict, now: float) -> float | None:
    transcript, mark = since.get('transcript'), since.get('mark', 0)
    if name in ('Stop', 'StopFailure'):
        return interrupted(transcript, mark)
    if name == 'UserPromptSubmit':
        esc = interrupted(transcript, mark)
        return esc if esc is not None else replied(transcript, mark)
    return ended(transcript, mark, now)


def tracked(payload: dict, tasks: dict, active: bool) -> dict:
    name   = payload.get('hook_event_name')
    tasks  = dict(tasks)
    task   = launched(payload) if name == 'PostToolUse' and active else None
    if task:
        tasks[task[0]] = task[1]
    if name == 'UserPromptSubmit':
        for told in NOTIFIED.findall(payload.get('prompt') or ''):
            tasks.pop(told, None)
    listed = payload.get('background_tasks')
    if name == 'Stop' and active and isinstance(listed, list):
        tasks = {str(t['id']): str(t.get('type')) for t in listed
                 if isinstance(t, dict) and t.get('id') and t.get('status') == 'running'}
    return tasks


def size(path: str | Path | None) -> int:
    try:
        return os.path.getsize(path) if path else 0
    except OSError:
        return 0


def hook(payload: dict, now: float | None = None) -> str | None:
    now  = time.time() if now is None else now
    name = payload.get('hook_event_name')
    sid  = payload.get('session_id')
    who  = payload.get('agent_id') or ''
    cwd  = payload.get('cwd') or os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    with locked():
        rows = events()
        run  = runs(rows).get(sid)
        mine = [r for r in rows if r.get('session') == sid and r.get('event') in ('start', 'end')]
        row  = dict(t=now, session=sid, project=Path(cwd).name)
        turn, tasks = doing(rows).get(sid, (False, {}))

        def put(new: dict) -> None:
            rows.append(new)
            append(new)

        logged  = None
        waiting = not run and mine[-1:] != [] and mine[-1].get('why') == WHY_WAITING
        since   = run or (next((r for r in reversed(mine) if r['event'] == 'start'), None)
                          if waiting else None)
        at      = turn_ended(name, since, now) if since and turn else None

        if at is not None:
            turn, tasks = False, {k: v for k, v in tasks.items() if v == 'shell'}
            if not tasks:
                put(dict(row, t=at, event='end', why=WHY_INTERRUPTED))
                run, waiting, logged = None, False, 'end'

        if run and now - run['heard'] >= STALE:
            put(dict(row, t=run['heard'] + STALE, event='end', why=WHY_QUIET))
            run, logged = None, 'end'
            turn, tasks = False, {}

        tasks = tracked(payload, tasks, bool(run or waiting))
        path  = payload.get('transcript_path')
        began = dict(row, event='start', cwd=cwd, transcript=path, mark=size(path),
                     tasks=dict(tasks))

        if at is not None and waiting:
            run = going_on(rows, sid, began)
            put(run)
            waiting, logged = False, 'start'

        opened = asks(rows, sid, tasks)
        done   = answered_by(opened, payload, waiting)
        for ask in done:
            put(dict(row, event='answered', ask=ask['id']))
        opened = [a for a in opened if a not in done]

        if done and waiting and not any(holds(a, turn, tasks) for a in opened) and name not in DECIDE_RUN_THEMSELVES:
            run = going_on(rows, sid, began)
            put(run)
            waiting, logged = False, 'start'

        ask = dict(row, event='ask', id=os.urandom(6).hex())
        if name == 'UserPromptSubmit':
            asked = ASKED.search(payload.get('prompt') or '')
            if not (run and turn) and (asked or known(rows, sid, now)):
                via = VIA_PROMPT if asked else VIA_AGAIN
                put(dict(going_on(rows, sid, began) if run else began, via=via))
                run, turn, logged = rows[-1], True, 'start'
        elif name in ('PreToolUse', 'PostToolBatch'):
            tool, args = payload.get('tool_name'), payload.get('tool_input') or {}

            if run:
                turn = turn or not who
            elif tool == 'Skill' and str(args.get('skill', '')).split(':')[-1] == 'robovac':
                put(dict(began, via=VIA_SKILL))
                run, turn, logged = rows[-1], True, 'start'
            elif resumes(rows, sid, who, now, opened):
                put(going_on(rows, sid, began))
                run, turn, logged = rows[-1], True, 'start'

        elif name == 'PermissionRequest' and (run or waiting):
            ask.update(kind='tool', agent=who, tool=payload.get('tool_name'),
                       keys=digest(payload.get('tool_input')))
            if who and path:
                own = Path(path).with_suffix('') / 'subagents' / f'agent-{who}.jsonl'
                ask.update(transcript=str(own), mark=size(own))
            put(ask)
            if run and ask['tool'] == 'AskUserQuestion' and holds(ask, turn, tasks):
                put(dict(row, event='end', why=WHY_WAITING))
                run, logged = None, 'end'
        elif name == 'Elicitation' and (run or waiting):
            put(dict(ask, kind='form', server=payload.get('mcp_server_name')))
            if run:
                put(dict(row, event='end', why=WHY_WAITING))
                run, logged = None, 'end'
        elif name == 'Notification' and payload.get('notification_type') in WAITS:
            if (run or waiting) and not opened:
                put(dict(ask, kind='notice'))
                opened = [rows[-1]]
            if run and any(holds(a, turn, tasks) for a in opened):
                put(dict(row, event='end', why=WHY_WAITING))
                run, logged = None, 'end'

        elif name in ('Stop', 'StopFailure') and (run or waiting):
            turn = False
            held = [a for a in opened if a.get('kind') == 'tool' and holds(a, turn, tasks)]
            if held and run:
                put(dict(row, event='end', why=WHY_WAITING))
                run, logged = None, 'end'
            elif not held and tasks and waiting:
                put(going_on(rows, sid, began))
                run, logged = rows[-1], 'start'
            elif not held and not tasks:
                why = 'finished' if name == 'Stop' else f"error: {payload.get('error', 'unknown')}"
                put(dict(row, event='end', why=why))
                run, logged = None, 'end'
        elif name == 'SessionEnd' and (run or known(rows, sid, now)):
            put(dict(row, event='end', why=WHY_CLOSED))
            run, turn, tasks, logged = None, False, {}, 'end'

        if doing(rows).get(sid, (False, {})) != (turn, tasks):
            put(dict(row, event='work', turn=turn, tasks=tasks))
        return logged


def say(line: str, sid: str | None, now: float | None = None) -> bool:
    text = ' '.join(line.split())[:140]
    with locked():
        rows = events()
        ends = [r.get('why') for r in rows if r.get('session') == sid and r.get('event') == 'end']

        if not text or not sid or not (runs(rows).get(sid) or ends[-1:] == [WHY_WAITING]):
            return False
        append(dict(t=time.time() if now is None else now, session=sid, event='say', text=text))
        return True


def drop(sid: str | None) -> bool:
    with locked():
        run = runs(events()).get(sid) if sid else None
        if not run:
            return False
        append(dict(t=time.time(), session=sid, project=run.get('project'), event='end',
                    why=WHY_REFUSED))
        return True


def main(argv: list[str]) -> int:
    if argv[1:2] == ['hook']:
        try:
            hook(json.load(sys.stdin))
        except Exception:
            pass
        return 0
    if argv[1:2] == ['say'] and len(argv) > 2:
        said = say(' '.join(argv[2:]), os.environ.get('CLAUDE_CODE_SESSION_ID'))
        print('noted' if said else 'no robovac run in this session, nothing noted')
        return 0
    if argv[1:2] == ['drop']:
        dropped = drop(os.environ.get('CLAUDE_CODE_SESSION_ID'))
        print('dropped' if dropped else 'no robovac run in this session, nothing dropped')
        return 0
    if argv[1:2] == ['live']:
        going = live()
        if '--json' in argv:
            print(json.dumps(going))
        for r in [] if '--json' in argv else going:
            print(f"{r['session']}  {r['project']}  "
                  f"since {time.strftime('%H:%M', time.localtime(r['t']))}")
        return 0
    if argv[1:2] == ['path']:
        print(LOG)
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
