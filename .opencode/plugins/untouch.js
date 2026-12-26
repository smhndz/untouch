// untouch for OpenCode 1 and 2: adds the skill and connects the hooks to the same script the other agents use.
import { readFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"
import { ask } from "../../hooks/ask.mjs"

const skills = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "skills")

// What the model should read in each session, and which sessions were already sent back to work once.
const notes = new Map()
const sentBack = new Set()

async function started(cwd, session, prompt) {
  if (sentBack.has(session) && prompt === notes.get(session)?.again) return
  sentBack.delete(session)
  const first = await ask({ hook_event_name: "SessionStart", session_id: session, cwd })
  const now = await ask({ hook_event_name: "UserPromptSubmit", session_id: session, cwd, prompt })
  notes.set(session, { text: [first.text, now.text].filter(Boolean).join("\n\n") })
}

async function stopped(cwd, session, send) {
  if (!notes.has(session) || sentBack.has(session)) return
  const { block } = await ask({ hook_event_name: "Stop", session_id: session, cwd })
  if (!block) return
  sentBack.add(session)
  notes.get(session).again = block
  await send(block)
}

const tool = (moment, cwd, session, name, input) =>
  ask({ hook_event_name: moment, session_id: session, cwd, tool_name: name, tool_input: input })

async function server({ client, directory }) {
  return {
    config: async (config) => {
      config.skills ??= {}
      config.skills.paths ??= []
      if (!config.skills.paths.includes(skills)) config.skills.paths.push(skills)
    },
    "chat.message": async ({ sessionID }, { parts }) => {
      const typed = parts.filter((p) => p.type === "text" && !p.synthetic).map((p) => p.text).join("\n")
      await started(directory, sessionID, typed.replace(/^"([^"]*)"$/, "$1")) // "opencode run" puts the prompt in quotes
    },
    "experimental.chat.system.transform": async ({ sessionID }, { system }) => {
      const text = notes.get(sessionID)?.text
      if (text) system.push(text)
    },
    "tool.execute.before": async ({ tool: name, sessionID }, { args }) => {
      const { block } = await tool("PreToolUse", directory, sessionID, name, args)
      if (block) throw new Error(block)
    },
    "tool.execute.after": async ({ tool: name, sessionID, args }, output) => {
      const { block } = await tool("PostToolUse", directory, sessionID, name, args)
      if (block) output.output += "\n\n" + block
    },
    event: async ({ event }) => {
      if (event.type !== "session.idle") return
      const id = event.properties.sessionID
      await stopped(directory, id, (text) =>
        client.session.promptAsync({ path: { id }, body: { parts: [{ type: "text", text }] } }))
    },
  }
}

async function setup(ctx) {
  if (!ctx?.skill?.transform) return // OpenCode 1 uses server()
  const cwd = ctx.location.directory
  const path = join(skills, "untouch", "SKILL.md")
  const [, head, content] = readFileSync(path, "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/)
  const description = head.match(/^description: (.*)$/m)[1].trim()
  await ctx.skill.transform((skills) => skills.add({ id: "untouch", name: "untouch", description, path, content }))

  await ctx.session.hook("prompt", (event) => started(cwd, event.sessionID, event.prompt.text))
  await ctx.session.hook("context", (event) => {
    const text = notes.get(event.sessionID)?.text
    if (text) event.system.push({ type: "text", text })
  })
  await ctx.tool.hook("execute.before", async (event) => {
    const { block } = await tool("PreToolUse", cwd, event.sessionID, event.tool, event.input)
    if (block) throw new Error(block)
  })
  await ctx.tool.hook("execute.after", async (event) => {
    if (event.status !== "completed") return
    const { block } = await tool("PostToolUse", cwd, event.sessionID, event.tool, event.input)
    if (!block) return
    const { content } = event.result
    event.result = {
      ...event.result,
      content: Array.isArray(content) ? [...content, { type: "text", text: block }] : [content, block].filter(Boolean).join("\n\n"),
    }
  })

  const closing = new AbortController()
  const listen = async () => {
    for await (const event of ctx.event.subscribe({ types: ["session.execution.succeeded"], signal: closing.signal })) {
      const sessionID = event.data.sessionID
      await stopped(cwd, sessionID, (text) => ctx.session.prompt({ sessionID, text }))
    }
  }
  listen().catch((error) => closing.signal.aborted || console.error("untouch:", error))
  return () => closing.abort()
}

export default { id: "untouch", server, setup }
