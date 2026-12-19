# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

One developer who runs robovac audit loops in Claude Code tabs alongside their own work, and opens
this app when they want to see what robovac is doing. It is eye candy first: something pleasant to
glance at, which also shows whether a run is going.

## Product Purpose

A small window showing a cozy room seen from straight above, where a robot vacuum sweeps while a
robovac run is going and docks when it ends. Success is a thing pleasant enough to keep open while
working, whose one signal, sweeping or docked, is never wrong.

## Positioning

The robot shows whether the agent in a robovac session is working, loop or not: sweeping while it
works, docked with its ! once it has stopped. What the widget shows comes from Claude Code hooks,
the session's transcript, and one line the run's agent writes at the start (`runs.py say`), shown
while its robot is hovered. Nothing else of the run shows: no task lists, no progress.

- **Robovac sessions:** a session becomes one when a prompt starts with `/robovac` (or `/loop` and
  then `/robovac`) or the Skill tool runs robovac. A prompt that only mentions `/robovac` does not
  count. It stays one until it closes or goes a week unheard from.
- **Out:** the robot goes out when a turn of the session's main agent starts. It stays out while
  the turn goes on, however long it thinks or a tool runs, since neither writes anything until it
  ends. A message typed mid-turn leaves it going.
- **Background work:** it stays out after the turn while a background shell or a background agent
  runs. A background shell's call names its task, a background agent's call returns at once naming
  its agent, each Stop lists the tasks still running, and a task that ends starts a turn of its own.
- **Docked:** it docks when the turn has ended with no background work running, when the session
  closes, or when something waits on you, so a loop waiting for its next wake is docked. A run heard
  nothing from for twelve hours counts as gone quiet.
- **Waits:** anything that stops the agent's flow docks it: a question or an MCP form as it opens,
  and a permission prompt or an MCP link left open about six seconds, so a prompt approved at once, as
  auto mode approves, never sends it home. A wait outranks background work, since the ! means it
  needs you, but not the turn's own: a prompt from an agent known to run in the background docks the
  robot only once the turn has ended.
- **Back out after a wait:** it goes out again once your answer has played out, not at your click.
  It stays docked until no ask that holds it is open, one asked after it docked included. An
  approved prompt closes when its call's result arrives, after the tool has run, and one denied
  without Esc when its agent's batch ends. A subagent's prompt denied with Esc closes at the
  interrupt line in that subagent's transcript, and a form closes at its result.
- **Subagents' prompts:** while only subagents' prompts wait, the main agent's next call or batch
  sends the robot out, since the main agent can start one only past a background prompt.
- **Esc:** Esc, and a prompt denied with it, run no hook, so the app watches the session's
  transcript for its interrupt line. An Esc ends the turn at once and stops every background agent
  but no background shell, so the robot docks unless a shell still runs. A robot docked waiting on
  you shows Interrupted from then.
- **Esc before the Stop hook:** an Esc in the instant between a turn's last reply and its Stop hook
  leaves no hook and no line. So a turn whose last reply ended it and has had no Stop for six
  seconds is over too, since its Stop hook starts within a tenth of a second and is killed at five.
  The hooks log either end at their next event.
- **Stop hooks that keep a turn going:** after a stop other than Esc, any tool call of the main
  agent counts as it working. So a turn another Stop hook keeps going docks its robot at the Stop
  and sends it back out at its next call. One that goes on only to reply stays docked. A subagent's
  call never counts, since no hook would end a run it started. The dock stays because the robovac
  Stop hook runs beside the others and cannot know one will keep the turn going: keeping the robot
  out would mean docking every turn only once every Stop hook has finished, a delay after every
  reply. Such a hook sets `hasOutput` true on the turn's `stop_hook_summary` line in the transcript,
  with one `hookErrors` entry if it blocks or one `hookAdditionalContext` entry if it adds context.
  `preventedContinuation` stays false either way.

## Operating Context

- An ordinary Mac app: it opens from `~/Applications`, Spotlight or the Dock, its window sits like
  any other (other windows can cover it), and closing the window quits it. It keeps its frame by
  autosave and no window state for macOS to reopen, so a forced quit never brings back a reopen
  prompt. A native macOS shell hosts a web view, which draws the room. It opens on the runs going
  now, all their suites in place at once, with no arrival played for a run that was already going.
- The rooms don't fill the window. The house floats on a glass panel, and the space round it is
  macOS's own glass material, blurring whatever is behind the widget.
- **Pan and zoom:** scrolling zooms round the pointer with a short glide, dragging pans, and a
  double click fits the whole house. The window moves by its top edge, or by ⌘-dragging anywhere.
- **Finding a robot:** an arrow key zooms in on the robot nearest the middle and the camera follows
  it. Right or up goes on to the next robot, left or down back to the one before, and esc or 0
  return to the whole house. Scrolling while following zooms the follow. A drag lets the robot go.
- **Hovering a robot** shows its run's one line, and, once its run has stopped, why.
- **A run that stops** sends its robot home and floats a ! over its dock, for every stop, a finished
  turn included. Ten minutes after the robot docks, or after the run's last stop when that is later
  (such as the turn finishing after a wait), its suite lifts out of the house, unless a later suite
  still has a run. The session's next turn takes the suite back. As the robot docks, the camera
  zooms in on it the way an arrow key does, even away from a robot an arrow key was following. Esc
  or 0 return to the house. A follow the camera took at a dock also lets go when a run starts or a
  room comes or goes, so a run that starts after the zoom is never off screen. A robot sent out
  again before it docks drives on home, docks, and goes back out within about a second, at the
  page's next look at its runs, with no ! and no zoom, the way a real robot vacuum empties its tank
  mid-pass, so nothing glitches. Stopped again before it docks, it stays docked.
- **The menus:** the app menu (About, Services, Hide, Hide Others, Show All, Quit), File with
  Close (⌘W), View with Fit the House (⌘0), and Window (Minimize, Zoom, Bring All to Front, and
  the tiling items macOS adds). The house's context menu, however it opens, fits it or quits. A
  double click on the top edge does what System Settings says for title bars, Fill included. The
  hooks alone start and stop the robots.
- **The icon** is the robot mid-turn on honey oak, drawn by `icon.py` from the house's own pieces
  in the house's pen, on macOS's icon grid.
- **Build:** `mac/build.sh` builds the app in a temporary folder and installs it as
  `~/Applications/Robovac.app`, the only copy. The house images come from the release pack
  `images.lock` names, fetched by `mac/images.sh`, so a build needs no Python. `images.sh build`
  remakes them and `images.sh publish` releases them. `icon.py build sweeping` remakes
  `mac/AppIcon.icns`.
- **The hooks:** the robovac skill's `scripts/runs.py hook` runs from the hooks hoipoi's
  install.sh adds to `~/.claude/settings.json`. It runs for UserPromptSubmit, every PreToolUse,
  PostToolUse, PostToolUseFailure, PostToolBatch, PermissionRequest, Elicitation and
  ElicitationResult, the Notifications that wait on you, Stop, StopFailure and SessionEnd. It
  appends to `~/.claude/robovac/runs.jsonl`. A waiting Notification does not say who asked, and two
  prompts can wait at once, so it logs each prompt and form as an ask (the agent, the tool and a
  digest of its input, never the input) and each answer it sees, so a wait ends when its last ask is
  answered. It also logs the turn and the background tasks as they move. It prints nothing and never
  holds a session up. The app reads that log as it opens and every two seconds after, and tells the
  page which runs are going. A new run takes the lowest free suite, which is set into the house, and
  then its robot drives out (a run already going when the app opens is shown out on its lanes).
- It can stay open for hours, so its CPU, GPU and battery cost matter.

## Capabilities and Constraints

- **The robot** charges on its dock until its run starts, then leaves it and slowly sweeps the open
  floor. When the run stops, it plans a route home from wherever it is, drives it and docks.
- **Several runs at once:** each run gets its own suite of three rooms, with its own robot and dock,
  up to nine runs. Suites are cut from one generated house like puzzle pieces, so each new run's
  suite slots into the ones showing. The first run gets the corner suite with the most windows, and
  the house grows block by block across to the opposite corner. The widget picks a house at random
  from a pool it was built with each time it opens.
- **Motion, after the layouts are settled:**
  - the robot drives, and its side brushes spin
  - the cat stirs now and then
  - leaves sway as if there were a little airflow
  - the lamps breathe very slightly
- **Rooms** are composed by rule (`furnish.py`) from the furniture catalog when the pool is built,
  and `widget.py build` generates, furnishes and draws the whole pool. A room the user approves is
  pinned so later builds keep it. Each carries its own furniture and its own grid of open floor,
  which the robot follows.

## Brand Commitments

- 2D and straight top-down, so the robot is never hidden behind a wall.
- Hand-drawn, detailed vector graphics in one fixed palette, shading style and shape style.
- Cozy: light colors, polished wood and warm lighting, with the wood set against black, white and
  chrome. Houseplants, definitely.
- The three isometric cutaway illustrations the user shared (two apartments and a café) set the
  vibe only. They are not top-down.
- **The robot is the Roborock Qrevo Curv 2 Flow, with its multifunctional dock,** drawn true to
  the real product:
  - **Robot:** a gloss-white disc 353 mm across and 119 mm tall. From the front, its top shows a
    pill with two buttons, a round turret, and a plain lid with the wordmark near the back. A
    bumper seam crosses the front, and grey side brushes poke out at the front corners. The
    roller mop is at the rear.
  - **Dock:** about 450 × 450 × 450 mm. It has a gloss-white rounded hood over a light-grey base,
    with a lid seam across the top. A grey ramp with a curved lip sticks out in front.
  - **Docking:** the robot backs in rear first, over the mat, and tucks its back half under
    the hood. Its front half rests on the mat.

  The source is Roborock's own product photos (roborockstore.com.au, `products/qrevo-curv-2-flow`).

## Evidence on Hand

- `screenshots/`: a still of the window, which the README shows, and a GIF of it running.
- The generated house images, in the release pack `mac/images.lock` names.

The shared illustrations are mood references, not material to trace or ship.

## Product Principles

1. **The signal is true.** The robot sweeps or docks by Positioning's rules alone.
2. **Motion is continuous.** Every move is driven from where the robot is. Nothing jumps.
3. **Calm enough to keep open while working,** in both look and cost.
4. **Catalog before rooms.** Every room is built from one shared furniture catalog in one style.
