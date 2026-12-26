// Ask the hook script from JavaScript, for agents whose plugins are JavaScript: OpenCode and Pi.
import { spawn } from "node:child_process"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const runner = join(dirname(fileURLToPath(import.meta.url)), "run.cmd")
const moments = ["PreToolUse", "SessionStart", "Stop"]
const changes = /^(edit|write|multiedit|patch|apply_patch|bash|shell)$/

/** Returns { block, text }: block is the reason to refuse, text is what the model should read. */
export function ask(event) {
  if (!moments.includes(event.hook_event_name) || (event.tool_name && !changes.test(event.tool_name)))
    return Promise.resolve({ block: "", text: "" })
  return new Promise((resolve) => {
    const windows = process.platform === "win32"
    const child = windows
      ? spawn("cmd.exe", ["/d", "/s", "/c", `""${runner}" plain"`], { windowsVerbatimArguments: true, windowsHide: true })
      : spawn("sh", [runner, "plain"])
    let out = "", err = ""
    child.stdout.setEncoding("utf8").on("data", (part) => (out += part))
    child.stderr.setEncoding("utf8").on("data", (part) => (err += part))
    child.stdin.on("error", () => {}) // the script may end without reading, its exit code still counts
    child.on("error", (error) => {
      console.error("untouch:", error.message)
      resolve({ block: "", text: "" })
    })
    child.on("close", (code) => {
      if (code && code !== 2) console.error(err.trim())
      resolve({ block: code === 2 ? err.trim() : "", text: code ? "" : out.trim() })
    })
    child.stdin.end(JSON.stringify(event))
  })
}
