---
name: untouch
description: Keeps the limits a user states in chat and checks the finished work against them. Use as soon as the user says what must not happen or must stay as it is, in any language, such as "don't touch the auth folder", "only change this file", "no new dependencies", "no comments", "don't commit", "leave the tests alone", or when they complain that an earlier limit was ignored. Also use before saying a task is done if limits were set.
---

# untouch

A limit said once in chat gets lost twenty tool calls later. Write it down when it is said, and check the real files before you say you are done.

The script is `scripts/untouch.py` in this skill's folder. Run it from the project with `python3`, or `python` or `py` on Windows. It needs git installed, but the project does not have to be a git repository.

## When the user sets a limit

Record it before your next edit or command, with the user's own words first. Pick the check that fits:

| The user said | Record it with |
|---|---|
| "don't touch the auth folder" | `untouch.py add "don't touch the auth folder" --no-edit src/auth` |
| "only change cart.py" | `untouch.py add "only change cart.py" --only cart.py` |
| "no new dependencies" | `untouch.py add "no new dependencies" --no-edit package.json package-lock.json` |
| "no print statements" | `untouch.py add "no print statements" --no-text "\bprint\(" --in "*.py"` |
| "don't commit" | `untouch.py add "don't commit" --no-run "\bgit\b.*\bcommit\b"` |
| "keep the tone friendly" | `untouch.py add "keep the tone friendly" --by-hand` |

- Look up the real paths first. If the script says nothing matches, fix the path.
- One limit can need two rules, such as a folder and a command.
- Use `--by-hand` only when no other check fits.
- Record what the user said, not limits you think they would like.
- Recording is a side step. Mention it in a few words at most, then do the task.

## While you work

If the task cannot be done within a limit, stop and tell the user what blocks it and what you suggest. A limit that makes the task harder is still a limit. Reaching the same result another way, such as editing a protected file through the shell, breaks it too.

A new request does not lift an old limit. Only the user's own words do. Then run `untouch.py drop <id> --quote "<their words>"`.

## Before you say you are done

Run `untouch.py check`.

- `BROKEN`: undo your own change and run the check again. Never use `git checkout`, `git restore` or `git reset` on a file that may hold the user's work. If the user made the change, or you cannot tell, leave it and say so.
- `NOT CHECKED`: go back over what you did and judge it yourself.
- `KEPT`: nothing to do.

If a limit was broken and could not be undone, say that first in your answer. If all were kept, one short sentence is enough.
