#!/bin/sh
adapter="$(cd "$(dirname "$(realpath "$0")")/.." && pwd)/adapter"
[ -d "$adapter" ] || exit 0
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"Before running a skill, check for %s/<skill name>.md. If it exists, read it and follow it where it disagrees with the skill."}}\n' "$adapter"
