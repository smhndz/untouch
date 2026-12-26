<h1 align="center"><img src="assets/cover.png" alt="Orange cover: hundreds of mouse cursors point at the word untouch and none of them touches it"></h1>

<p align="center"><b>Your coding agent keeps the limits you state in chat.</b></p>

<p align="center">
  <a href="#install"><img src="https://img.shields.io/badge/Claude_Code-plugin-d97757" alt="Claude Code plugin"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2f6feb" alt="License: MIT"></a>
</p>

<p align="center"><a href="#install">Install</a> · <a href="#use">Use</a> · <a href="#why">Why</a> · <a href="README.ar.md">العربية</a></p>

You said "don't touch `vendor/`". Forty tool calls later, it touched `vendor/`. This skill writes your limit down when you say it, blocks edits that break it, and checks the real files before the agent may finish.

```text
you    Don't touch src/auth. Clean up the login flow.
agent  Edit src/auth/login.py

       Blocked. The user set this limit:
       #1 "Don't touch src/auth" (do not change: src/auth)
```

## Install

Needs git and Python 3.8 or newer.

**Claude Code**

```text
/plugin marketplace add smhndz/untouch
/plugin install untouch@untouch
```

**Codex and other agents** (records and checks, but does not block; not tested in Codex yet)

```bash
npx skills add smhndz/untouch
```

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
    <td align="center" width="33%"><a href="https://github.com/smhndz/unhide"><img src="https://raw.githubusercontent.com/smhndz/unhide/main/assets/cover.png" alt="unhide"></a><br><b>unhide</b><br>Stops hidden errors</td>
    <td align="center" width="33%"><a href="https://github.com/smhndz/unrush"><img src="https://raw.githubusercontent.com/smhndz/unrush/main/assets/cover.png" alt="unrush"></a><br><b>unrush</b><br>Answers before it edits</td>
    <td align="center" width="33%"><a href="https://github.com/smhndz/topout"><img src="https://raw.githubusercontent.com/smhndz/topout/main/assets/cover.png" alt="topout"></a><br><b>topout</b><br>Builds a whole system</td>
  </tr>
</table>

## License

[MIT](LICENSE)
