#!/bin/bash
input=$(cat)
marker="${TMPDIR:-/tmp}/claude-clear-title/$(jq -r .session_id <<<"$input")"
case $(jq -r .hook_event_name <<<"$input") in
  SessionStart)
    mkdir -p "$(dirname "$marker")" && touch "$marker" ;;
  UserPromptSubmit)
    [ -f "$marker" ] || exit 0
    rm -f "$marker"
    jq '{hookSpecificOutput: {hookEventName: "UserPromptSubmit", sessionTitle: (.prompt | gsub("\\s+"; " ") | ltrimstr(" ") | .[0:40])}}' <<<"$input" ;;
esac
