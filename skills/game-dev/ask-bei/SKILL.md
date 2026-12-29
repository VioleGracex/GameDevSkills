---
name: ask-bei
description: "Ask Gemini, ChatGPT or Suno through the open browser."
---

# /ask-bei — OmniRoute BEI Zero-Quota Browser Assistant

Use this skill whenever the user invokes `/ask-bei`, `/bei`, or asks to query their browser session (Gemini Web, ChatGPT Web, Suno) to save API quota.

---

## 🔒 Strict Boundary Guardrails (CRITICAL)

1. **NEVER analyze, search, read, or edit the source code** of OmniRoute (`D:\GeminiWeb\OmniRoute-BEI\src\...`) or the Chrome extension (`D:\GeminiWeb\OmniRoute-BEI\extensions\...`) when executing this command.
2. Treat the BEI bridge strictly as a **black-box HTTP API** at `http://127.0.0.1:58930`.
3. Only use the CLI runner `scripts/bei-ask.mjs` or the MCP tool `omniroute_bei_chat` to fetch answers.

---

## 🚀 Execution Workflow

### 1. Parse Arguments from User Input
Supported optional flags:
- `--provider gemini|chatgpt` (Default: `gemini`)
- `--browser chrome|brave|edge` (Default: auto-detect open browser)
- `--email <address>` (Target a specific logged-in Google or ChatGPT profile)

### 2. Dispatch via CLI Runner
Run the request using `run_command`:
```powershell
node D:\GeminiWeb\OmniRoute-BEI\scripts\bei-ask.mjs "<prompt>" [--provider <provider>] [--browser <browser>] [--email <email>]
```

Or call the MCP tool:
```json
{
  "name": "omniroute_bei_chat",
  "arguments": {
    "prompt": "<prompt>",
    "provider": "<provider>"
  }
}
```

### 3. Handle Responses
- **Success**: Return the answer directly to the user with a badge indicating `[BEI: <provider>-web | 0 Tokens Billed]`.
- **Extension Disconnected**: Instruct the user:
  > *"The BEI bridge is running, but the extension is disconnected. Open your Gemini/ChatGPT tab in Chrome/Brave and click the extension icon or reload button."*
- **Bridge Offline**: Instruct the user:
  > *"Start the BEI bridge by double-clicking `D:\GeminiWeb\OmniRoute-BEI\run.cmd`."*

---

## 🎯 Example Usages
- `/ask-bei what is the fastest sorting algorithm?`
- `/ask-bei --provider chatgpt write a python script for file hashing`
- `/ask-bei --browser brave explain quantum entanglement in 2 sentences`

<!-- mf-references:start -->
## Reference images (never skip)
- Pass every reference image in `images`: an array of absolute file paths, one per image (`images[0]` is the main subject). That exact name only: `referenceImages`, `references`, `refs` and the like are wrong.
- Never only mention a reference in the prompt. A prompt that talks about an attached or reference image while `images` is empty is rejected before sending; pass `noReferences: true` only if no image is meant.
- In the prompt, refer to images by position: "Image 1 is the character, image 2 is the pose".
- After the job, check `References sent: N` in the result. If N is lower than the images you meant, generate again with the right `images`.
- Full argument list, types, response and error formats: call `mythic_help` (or read `docs/AI_MANUAL.md`).
<!-- mf-references:end -->

## Full description (for search)
Directly query active browser sessions (Gemini Web, ChatGPT Web, Suno) via the OmniRoute BEI bridge (127.0.0.1:58930) with ZERO API quota consumption. Trigger with /ask-bei, /bei, or "ask bei".
