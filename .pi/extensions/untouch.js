// untouch for Pi: connects the hooks to the same script the other agents use. Pi finds the skill by itself.
import { ask } from "../../hooks/ask.mjs"

export default function (pi) {
  let sentBack = false
  const send = (moment, ctx, more) =>
    ask({ hook_event_name: moment, session_id: ctx.sessionManager.getSessionId(), cwd: ctx.cwd, ...more })

  pi.on("before_agent_start", async (event, ctx) => {
    if (event.messageType === "custom") return
    sentBack = false
    const first = await send("SessionStart", ctx)
    const now = await send("UserPromptSubmit", ctx, { prompt: event.prompt })
    const text = [first.text, now.text].filter(Boolean).join("\n\n")
    if (text) return { systemPrompt: event.systemPrompt + "\n\n" + text }
  })

  pi.on("tool_call", async (event, ctx) => {
    const { block } = await send("PreToolUse", ctx, { tool_name: event.toolName, tool_input: event.input })
    if (block) return { block: true, reason: block }
  })

  pi.on("tool_result", async (event, ctx) => {
    if (event.isError) return
    const { block } = await send("PostToolUse", ctx, { tool_name: event.toolName, tool_input: event.input })
    if (block) return { content: [...event.content, { type: "text", text: block }] }
  })

  pi.on("agent_before_settle", async (event, ctx) => {
    if (sentBack) return
    const { block } = await send("Stop", ctx)
    if (!block) return
    sentBack = true
    return {
      entries: [...event.entries, { type: "custom_message", customType: "untouch", content: block, display: true }],
      continue: true,
    }
  })
}
