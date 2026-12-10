#!/usr/bin/env python3
import json
import re
import shlex
import sys

BULK_PATHSPECS = {".", "./", ":/", ":/:", ":(top)", "*", "-A", "--all", "--no-ignore-removal"}


def bulk_add_arg(segment):
    try:
        tokens = shlex.split(segment, posix=True)
    except ValueError:
        tokens = segment.split()
    if "git" not in tokens:
        return None
    rest = tokens[tokens.index("git") + 1 :]
    while rest and rest[0] != "add":
        if rest[0] in ("-C", "-c", "--git-dir", "--work-tree"):
            rest = rest[2:]
        elif rest[0].startswith("-"):
            rest = rest[1:]
        else:
            return None
    if not rest:
        return None
    for arg in rest[1:]:
        if arg in BULK_PATHSPECS or re.fullmatch(r"-[a-zA-Z]*A[a-zA-Z]*", arg):
            return arg
    return None


command = json.load(sys.stdin).get("tool_input", {}).get("command", "")
for segment in re.split(r"&&|\|\||[;|\n]", command):
    arg = bulk_add_arg(segment)
    if arg:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": f"`git add {arg}` は未追跡のローカル作業ファイルまで巻き込むので禁止。コミットするファイルをパスで明示して git add すること。",
                    }
                },
                ensure_ascii=False,
            )
        )
        break
