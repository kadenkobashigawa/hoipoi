# Robovac

Robovac is a macOS app that shows each running `/robovac` session as a robot vacuum in a top-down
house. Each session gets a suite of three rooms with its own robot and dock, and up to nine
sessions show at once.

<p align="center">
  <img src="screenshots/robovac-window.png" width="600"
       alt="The Robovac window: two suites of rooms on a glass panel, each with its own robot">
</p>

## Build and run

You need macOS 13 or later and Apple's Command Line Tools. Install them with
`xcode-select --install`.

```bash
mac/build.sh
open ~/Applications/Robovac.app
```

`build.sh` downloads the house images if they're out of date, compiles the app, and installs it in
`~/Applications`, so it opens from Spotlight or the Dock. Build it on each Mac, because Gatekeeper
blocks a copy sent by AirDrop or downloaded. The app doesn't need to stay open: open it mid-run and
it shows the robots already sweeping.

## What the robots do

- **Sweeping** while the agent works, including after the turn ends if a background shell or agent
  is still running.
- **Docked**, with a **!** over the dock, when nothing is running, the session has closed, or
  something is waiting on you.

A permission prompt docks the robot only after about six seconds, so a prompt you approve right
away doesn't send it home. Once nothing waits on you, the robot goes back out. When a robot docks,
the camera zooms in on it, and hovering over a robot shows its status line and why it stopped.
[PRODUCT.md](PRODUCT.md) covers the edge cases, such as Esc and subagents' prompts.

## Controls

Scroll to zoom, drag to pan, and double-click to fit the whole house. Press an arrow key to follow
the robot nearest the middle, then right or up for the next robot and left or down for the one
before. Esc or 0 shows the whole house again.

## Privacy

Everything stays on your Mac, so sessions on another Mac don't show. hoipoi's hooks write to
`~/.claude/robovac/runs.jsonl`, and the app checks it every two seconds. Set `ROBOVAC_RUNS` to point
the app at a different log. For each `/robovac` session, the log records:

- when each run starts and stops, with its folder and transcript path;
- its status line, whether its turn is open, and the id and kind of each background task still
  running;
- each permission prompt: the agent, the tool, and a hash of each input value, never the value
  itself, plus the transcript path when a subagent asked;
- each MCP form and its server, and each waiting notice that arrives with no prompt or form open;
- each answer.
