# Set up this brain

For the AI tool that was asked to do it. Work briefly and in my language, and ask one question at a time. BRAIN below is this folder's full path, written with forward slashes.

The files with capital names, START.md, SAVE.md and SETUP.md, belong to the brain, and an update replaces them. All others are mine.

## Connect
1. If this folder is in a place that gets cleaned, such as Downloads or a temporary folder, offer to move it to `~/brain` first. Never put it over a folder that exists.
2. Find your tool under Tools. If its lines are already in place and the path is right, say so and go to step 5.
3. Say in one sentence what will change, show the exact lines and the files they go into, and add: "This tool will then read the brain in every chat and can save in it. Say 'disconnect my shared brain' to undo this." Ask: "Shall I make these changes?" Add to a file that exists; never replace it and never repeat a heading it already has. Open the files again afterwards and check them. Then note in connections.md, beside this file, one line for each thing you really added: `date | tool | file | what was added`. If you cannot write a file, give me the exact text, say where it goes, and say that setup is not finished.
4. Look in your own memory and in the personal instructions you load for me. Suggest at most five rules that would help in every tool, numbered, each with its source. Leave out secrets, private matters, work or project instructions, and what this brain already says. If one contradicts the brain, say so and do not settle it yourself. Say: "Every tool connected to this folder can read what you save here. Which numbers should I save, if any?" Save only my picks, following SAVE.md. If a pick also stays in your own memory, tell me, because the two can drift apart. Nothing to suggest? Say so in one line and ask nothing.
5. Tell me how to see it work. In a new chat, because open ones do not have the brain yet: a small task that a saved rule should change, without naming the rule, then "Quote the rule you followed and name its file." If nothing is saved yet, give me one rule to say first, such as "Remember: I write prices as 40 euros."

End with this sentence for the next tool, with the real path: "Set up my shared brain: follow BRAIN/SETUP.md"

## Update
When I say "update my shared brain": get START.md, SAVE.md and SETUP.md from the folder `brain` at the address in the last line of this file. Tell me in a few lines what changes and ask before you replace anything. If one of the three holds a rule of mine, save it in its place first, following SAVE.md. Replace only these three.

## Move
When the folder has a new place: change the path everywhere connections.md says it was added, and in connections.md too. Name the tools whose files you could not change.

## Disconnect
When I say "disconnect my shared brain": take out exactly what connections.md says was added for you, and nothing else, even on the same line. No entry there? Show me what you would take out and ask. Open the files again and check them, then remove your lines from connections.md. The folder stays; deleting it is up to me. If connections.md names other tools, tell me that they are still connected.

## Tools
`~` is the user folder, such as `C:/Users/you`. Claude Code and Codex were tried; the others come from their own documents.

THE SENTENCE, for every tool except Claude Code:

```text
Before acting, read BRAIN/START.md and BRAIN/me.md, my shared brain, and follow them. If you cannot read them, say so. Save my corrections, rules and decisions there, not in your own memory.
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
Version 0.1.0, from https://github.com/eneskir/shared-second-brain
