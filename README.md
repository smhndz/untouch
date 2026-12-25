# i-said-dont

**Your coding agent keeps the limits you state in chat.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [العربية](README.ar.md)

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
/plugin marketplace add smhndz/i-said-dont
/plugin install i-said-dont@i-said-dont
```

**Codex and other agents** (records and checks, but does not block; not tested in Codex yet)

```bash
npx skills add smhndz/i-said-dont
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

- Limits live in `.i-said-dont/` in your project. It stays out of your commits, and deleting it forgets everything.
- Edits made through a shell command are not blocked. They are caught when the agent tries to finish, and it is sent back once.
- If you edit a protected file yourself, the agent is told to leave your change alone and mention it.
- It adds some delay, often 10 to 30 seconds in my test chats.
- I have not shown that it lowers the number of broken limits. In 14 short test chats without it, Claude Haiku broke none. If your agent ignores a limit in real work, please [open an issue](https://github.com/smhndz/i-said-dont/issues) with the task.

## License

[MIT](LICENSE)
