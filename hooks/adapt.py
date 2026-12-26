#!/usr/bin/env python3
"""Run this plugin's hook for agents that each describe the same moment in their own way.

adapt.py            Claude Code and Codex: the hook's own format, passed through
adapt.py plain      any agent's names in, the hook's own exit code and text out
adapt.py AGENT      that agent's names in, its JSON answer out: cursor, copilot, antigravity
"""
import contextlib
import io
import json
import os
import runpy
import sys

NAME = "untouch"
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", NAME, "scripts", NAME + ".py")

EVENTS = {
    "sessionstart": "SessionStart",
    "pretooluse": "PreToolUse",
    "posttooluse": "PostToolUse",
    "userpromptsubmit": "UserPromptSubmit", "beforesubmitprompt": "UserPromptSubmit", "preinvocation": "UserPromptSubmit",
    "stop": "Stop",
}
SHELLS = {"bash", "powershell", "shell", "run_command"}
EDITS = {"edit", "write", "multiedit", "notebookedit", "create", "delete", "write_file", "edit_file", "patch", "apply_patch"}


def first(given, *names):
    return next((given[n] for n in names if given.get(n)), None)


def pair(given):
    return {"old_string": first(given, "old_string", "oldString", "oldText", "old_str", "Target") or "",
            "new_string": first(given, "new_string", "newString", "newText", "new_str", "Replacement",
                                "content", "contents", "Content", "file_text") or ""}


def plain(event):
    """The same event with the names the hook script knows."""
    call = event.get("toolCall") or {}
    tool = event.get("tool_name") or call.get("name") or ""
    given = event.get("tool_input") or call.get("args") or {}
    if isinstance(given, str):
        try:
            given = json.loads(given)
        except ValueError:
            given = {"command": given}
    if not isinstance(given, dict):
        given = {}
    patch = next((v for v in given.values() if isinstance(v, str) and v.lstrip().startswith("*** Begin Patch")), None)
    if tool.lower() in SHELLS:
        tool, given = "Bash", {"command": str(first(given, "command", "CommandLine") or "")}
    elif tool.lower() in EDITS and patch:
        tool, given = "apply_patch", {"command": patch}
    elif tool.lower() in EDITS:
        path = first(given, "file_path", "filePath", "path", "Path", "notebook_path")
        many = first(given, "edits", "Edits")
        tool = "Edit"
        given = dict(pair(given), file_path=path or "")
        if isinstance(many, list):
            given["edits"] = [pair(e) for e in many if isinstance(e, dict)]
    folders = event.get("workspace_roots") or event.get("workspacePaths") or [None]
    name = str(event.get("hook_event_name") or event.get("hookEventName") or "")
    return {
        "hook_event_name": EVENTS.get(name.lower(), name),
        "session_id": first(event, "session_id", "conversation_id", "conversationId"),
        "cwd": event.get("cwd") or folders[0] or os.environ.get("CURSOR_PROJECT_DIR") or os.getcwd(),
        "prompt": first(event, "prompt", "lastUserInput") or "",
        "tool_name": tool,
        "tool_input": given,
        "stop_hook_active": bool(first(event, "stop_hook_active", "loop_count", "continuationActive")),
    }


def run(event):
    """Run the hook script on an event and return its exit code, its output and its complaint."""
    out, err = (io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="\n", write_through=True) for _ in range(2))
    given = io.TextIOWrapper(io.BytesIO(json.dumps(event).encode("utf-8")))
    before, sys.stdin, sys.argv = sys.stdin, given, [SCRIPT, "hook"]
    code = 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            runpy.run_path(SCRIPT, run_name="__main__")
    except SystemExit as done:
        code = done.code or 0
    finally:
        sys.stdin = before
    return (code,) + tuple(s.buffer.getvalue().decode("utf-8").strip() for s in (out, err))


def tell(agent, event, text):
    """Add text to what the model reads."""
    name = event.get("hook_event_name") or event.get("hookEventName")
    if agent == "cursor":
        return None if name == "beforeSubmitPrompt" else {"additional_context": text}  # it has no field for it
    if agent == "copilot":
        return {"additionalContext": text}
    if name == "PostToolUse":
        return {"overwriteResult": ((event.get("result") or "") + "\n\n" + text).strip()}
    if event.get("invocationNum"):  # the same prompt again, later in the turn
        return None
    return {"injectSteps": [{"systemMessage": {"systemMessage": text}}]}


def refuse(agent, event, moment, text):
    """Stop the tool call, or send the agent back to work."""
    if moment == "PostToolUse":
        return tell(agent, event, text)
    if moment == "PreToolUse":
        return {"cursor": {"permission": "deny", "user_message": text, "agent_message": text},
                "copilot": {"permissionDecision": "deny", "permissionDecisionReason": text},
                }.get(agent, {"decision": "deny", "reason": text})
    if event.get("status") in ("aborted", "error") or event.get("terminationReason") in ("USER_CANCELED", "ERROR"):
        return None
    return {"cursor": {"followup_message": text},
            "copilot": {"decision": "block", "reason": text},
            }.get(agent, {"decision": "continue", "reason": text})


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    agent = sys.argv[1] if len(sys.argv) > 1 else ""
    if not agent:
        sys.argv = [SCRIPT, "hook"]
        runpy.run_path(SCRIPT, run_name="__main__")
        return 0
    event = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    asked = plain(event)
    code, said, complaint = run(asked)
    if agent == "plain":
        print(said)
        print(complaint, file=sys.stderr)
        return code
    if code == 2:
        answer = refuse(agent, event, asked["hook_event_name"], complaint)
    else:
        answer = tell(agent, event, said) if said else None
        if complaint:
            print(complaint, file=sys.stderr)
    if answer:
        print(json.dumps(answer, ensure_ascii=False))
    elif agent == "antigravity":
        print("{}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        # Some agents refuse the user's edit when a hook crashes, so only say it.
        print("%s: %s" % (NAME, e), file=sys.stderr)
        sys.exit(1 if len(sys.argv) < 2 or sys.argv[1] in ("hook", "plain") else 0)
