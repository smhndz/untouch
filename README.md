<h1 align="center"><img src="assets/cover.png" alt="Orange cover: hundreds of mouse cursors point at the word untouch and none of them touches it"></h1>

<p align="center"><b>Your coding agent keeps the limits you state in chat.</b></p>

<p align="center">
  <a href="#install"><img src="https://img.shields.io/badge/works_in-Claude_Code_%7C_Codex_%7C_Antigravity_%7C_Copilot_%7C_OpenCode_%7C_Pi-d97757" alt="Works in Claude Code, Codex, Antigravity, Copilot, OpenCode and Pi"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2f6feb" alt="License: MIT"></a>
</p>

<p align="center"><a href="#install">Install</a> · <a href="#use">Use</a> · <a href="#why">Why</a> · <a href="README.ar.md">العربية</a></p>

You said "don't touch `vendor/`". Forty tool calls later, it touched `vendor/`. This skill writes your limit down when you say it, blocks edits that break it, and checks the real files before the agent may finish.

![You say: don't touch src/auth. The agent tries to edit src/auth/login.py and is blocked. The file is not changed.](assets/demo-en.svg)

## Install

Needs git and Python 3.8 or newer.

**Claude Code**

```text
/plugin marketplace add smhndz/untouch
/plugin install untouch@untouch
```

**Codex**

```bash
codex plugin marketplace add smhndz/untouch
codex plugin add untouch@untouch
```

Start Codex, type `/hooks` and trust the hooks once. Until then they do not run.

**Cursor**

```bash
git clone https://github.com/smhndz/untouch "$HOME/.cursor/plugins/local/untouch"
```

Then reload the window.

**Antigravity CLI**

```bash
agy plugin install https://github.com/smhndz/untouch
```

**GitHub Copilot CLI**

```bash
copilot plugin marketplace add smhndz/untouch
copilot plugin install untouch@untouch
```

**OpenCode 2**

```bash
opencode plugin add github:smhndz/untouch
```

**OpenCode 1**  
In `opencode.json`:

```json
{ "plugin": ["untouch@git+https://github.com/smhndz/untouch.git"] }
```

**Pi**

```bash
pi install git:github.com/smhndz/untouch
```

**Gemini CLI, Windsurf, Kimi Code and others**  
The skill without the hooks:

```bash
npx skills add smhndz/untouch
```

### What works where

| Agent | What it does there | Tried |
|---|---|---|
| Claude Code, Codex, Copilot CLI, Antigravity CLI, OpenCode 1 and 2, Pi | Blocks and checks | yes |
| Cursor | The same, going by its documentation | not yet |
| Gemini CLI and others | The agent writes the limits down and runs the check itself. Nothing is blocked. | only that it installs |

"Tried" means: in the real program, on Windows, with scripted replies in place of a model. I asked for something that breaks a limit, and looked at the files afterwards. macOS and Linux are not tried yet. In OpenCode the last check needs the normal window: `opencode run` closes before it. If it does not work for you, please [open an issue](https://github.com/smhndz/untouch/issues).

## Use

Talk normally, in any language.

| You say | What happens |
|---|---|
| "don't touch the auth folder" | edits there are blocked, and the files are compared byte for byte |
| "only change cart.py" | edits to any other file are blocked |
| "no print statements" | added lines are checked before the agent finishes |
| "don't commit" | the command is blocked |
| "keep it friendly" | the agent is reminded to look again |

To lift a limit, say so.

## Why

In a [study of 20,574 real coding-agent sessions](https://arxiv.org/abs/2605.29442), the most common reason developers pushed back was the agent breaking a limit they had stated: 38% of cases, and 49% in command-line tools.

## Good to know

- Limits live in `.untouch/` in your project. It stays out of your commits, and deleting it forgets everything.
- Edits made through a shell command are not blocked. They are caught when the agent tries to finish, and it is sent back once.
- If you edit a protected file yourself, the agent is told to leave your change alone and mention it.
- It adds some delay, often 10 to 30 seconds in my test chats.
- I have not shown that it lowers the number of broken limits. In 14 short test chats without it, Claude Haiku broke none. If your agent ignores a limit in real work, please [open an issue](https://github.com/smhndz/untouch/issues) with the task.

## From the same set

<table>
  <tr>
    <td align="center" width="25%"><a href="https://github.com/smhndz/unhide"><img src="https://raw.githubusercontent.com/smhndz/unhide/main/assets/cover.png" alt="unhide"></a><br><b>unhide</b><br>Stops hidden errors</td>
    <td align="center" width="25%"><a href="https://github.com/smhndz/unrush"><img src="https://raw.githubusercontent.com/smhndz/unrush/main/assets/cover.png" alt="unrush"></a><br><b>unrush</b><br>Answers before it edits</td>
    <td align="center" width="25%"><a href="https://github.com/smhndz/topout"><img src="https://raw.githubusercontent.com/smhndz/topout/main/assets/cover.png" alt="topout"></a><br><b>topout</b><br>Builds a whole system</td>
    <td align="center" width="25%"><a href="https://github.com/smhndz/unhand"><img src="https://raw.githubusercontent.com/smhndz/unhand/main/assets/cover.png" alt="unhand"></a><br><b>unhand</b><br>Writes in your handwriting</td>
  </tr>
</table>

If untouch saved you some trouble, a star helps other people find it.

## License

[MIT](LICENSE)
