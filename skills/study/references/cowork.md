# Build the map in Cowork

The scripts run on the person's computer, and you publish the page from the container.

1. The repository or notes folder must be a connected folder (`ls $HOME/mnt/` in `device_bash`).
   If it isn't, ask the person to connect it, and stop.
2. Copy `scripts`, `assets` and `vendor` from `${CLAUDE_SKILL_DIR}` to
   `<folder>/.study/.skill/` on every build, side by side, without `__pycache__` or `*.pyc`.
   `device_commit_files` takes at most 50 single files a call.
3. Run steps 1 to 4 of SKILL.md's "Build the map" with `device_bash`, `GIT_OPTIONAL_LOCKS=0` on
   each command, `S` set to `<folder>/.study/.skill/scripts` under `$HOME/mnt/`, the scope as a
   path under `$HOME/mnt/`, and `--artifact` on `page.py`. If the VM's network allowlist refuses
   a download, tell the person which one, and stop. Never retry it another way.
4. Stage `map.html` with `device_stage_files`, using its path on the computer: the part of `w` after
   the connected folder, joined to the computer's path of `<folder>`. Publish the staged file with
   the Artifact tool, and after each rebuild publish again from the same staged path, so the link
   stays.
