# Set up this brain

For the AI tool that was asked to do it. Do the four steps in order, briefly and in my language. Ask me at most three questions, one at a time, and wait for each answer. BRAIN below is this folder's full path, written with forward slashes.

## 1. Connect
Find your tool under "Tools". If its lines are already in place, say so and go to step 2.

Otherwise say in one sentence what will change, show the exact lines and the files they go into, and ask: "Shall I make these changes?" Add to a file that exists; never replace it and never repeat a heading it already has. Open the file again afterwards and check it. If you cannot write it, give me the exact text, say where it goes, and say that setup is not finished.

## 2. Bring what you know
Look in your own memory and in the personal instructions you load for me. Suggest at most five rules that would help in every tool, numbered, each with its source. Leave out secrets, private matters, work or project instructions, and what this brain already says. If one contradicts the brain, say so and do not settle it yourself.

Say: "Every tool connected to this folder can read what you save here. Which numbers should I save, if any?" Save only my picks, following SAVE.md. If a pick also stays in your own memory, tell me, because the two can drift apart. Nothing to suggest? Say so in one line and ask nothing.

## 3. Learn my taste
Only if the last line of this file says "not done yet".

Make three finished versions of one small thing I could use today. Change one thing between them, and do not say what it is. Ask: "Which would you actually use? Pick A, B or C and I will remember what you like about it. Add once if I should not remember it, or say none."

Turn my pick into one short rule, limited to that kind of work, and save it, following SAVE.md. Give me the version I picked once more, ready to copy, with the rule under it, so I can correct the rule. Then change the last line of this file to "Taste round: done", also after "once" or "none".

## 4. Try it
Give me two messages for a new chat, in another connected tool if there is one: a small task that a saved rule should change, without naming the rule, and then "Quote the rule you followed and name its file." Tell me here what I should see. If nothing is saved yet, say the test has to wait.

End with this sentence for the next tool, with the real path: "Set up my shared brain: follow BRAIN/SETUP.md"

## Tools
`~` is the user folder, such as `C:/Users/you`.

THE SENTENCE, for every tool except Claude Code:

```text
Before acting, read and follow BRAIN/START.md, my shared brain. If you cannot read it, say so. Save my corrections, rules and decisions there, not in your own memory.
```

**Claude Code.** Add this line to `~/.claude/CLAUDE.md`, starting with `~` when the brain is in the user folder. A space in the path gets a backslash before it:

```text
@BRAIN/START.md
```

To read and save there without asking each time, add two rules to `~/.claude/settings.json`. For a brain in the user folder they look like this; for one elsewhere, `D:/notes/brain` is written `//d/notes/brain`:

```json
{
  "permissions": {
    "allow": ["Read(~/brain/**)", "Edit(~/brain/**)"]
  }
}
```

**Codex.** Add THE SENTENCE to `~/.codex/AGENTS.md`, or to `~/.codex/AGENTS.override.md` if that file exists, because Codex then reads only that one. Its sandbox writes only inside the project, so add the brain to `~/.codex/config.toml`, or to the list that is already there:

```toml
[sandbox_workspace_write]
writable_roots = ["BRAIN"]
```

This holds from the next chat on; until then, saving here may need my approval.

**Antigravity.** Add THE SENTENCE to `~/.gemini/GEMINI.md`, not to `AGENTS.md` beside it as well, because both are loaded. When it asks to write outside the project, allow this folder only.

**Other tools.** Add THE SENTENCE to the file the tool reads in every session. If the tool asks to write to this folder, allow this folder only.

| Tool | Where THE SENTENCE goes |
|---|---|
| Copilot CLI | `~/.copilot/copilot-instructions.md` |
| Cursor | Settings, User Rules |
| DeepSeek Harness | `~/.dsh/AGENTS.md` |
| Devin | `~/.config/devin/AGENTS.md`, on Windows `%APPDATA%/devin/AGENTS.md` |
| Hermes | `~/.hermes/SOUL.md`, on Windows `%LOCALAPPDATA%/hermes/SOUL.md` |
| Kimi Code | `~/.kimi-code/AGENTS.md` |
| Kiro | a file in `~/.kiro/steering/` |
| OpenClaw | `AGENTS.md` in its workspace |
| OpenCode | `~/.config/opencode/AGENTS.md`; once this file exists, OpenCode no longer reads `~/.claude/CLAUDE.md` |
| Qwen Code | `~/.qwen/QWEN.md` |

---
Taste round: not done yet
