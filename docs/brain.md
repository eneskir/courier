# The brain folder

One folder of plain text that every AI tool on your computer reads and writes: your rules, your decisions, where your projects stand. Correct one tool and the others know it too. It needs no program and no account, and it opens in any editor, Obsidian included.

Tried with Claude Code and Codex on Windows, in both directions (`dev/brain_proof.py` holds the questions). The other tools are set up from their own documents and were not tried.

`START.md` is the only file loaded in every session, under 1,200 characters with the line that points to it. Everything else is opened when a task needs it.

| File | What it holds | When it is read |
|---|---|---|
| `START.md` | how you like to work, one line per topic, when to save | every session |
| `SAVE.md` | how to save | when something is saved |
| `rules/<topic>.md` | short rules, one per line | when a task matches the topic |
| `decisions/<project>/<subject>.md` | what was decided, why, what was rejected | when it matters |
| `projects/<name>.md` | where a project stands and what is next | when you work on it |
| `history.md` | old versions of rules and decisions | when you ask about the past |

The folders appear when the first thing is saved in them. What a file says is what holds now: an old version leaves the file and goes to `history.md`, so no tool can take it for the current one.

## Set it up

1. Download this repository (Code, Download ZIP), unzip it and move its `brain` folder to a place you will keep, such as `C:/Users/you/brain`. Inside an Obsidian vault is fine.
2. Open `START.md` and make "With me" yours. A few lines are enough.
3. Tell each tool, with your own path and the web address of this page:

   > Connect yourself to my shared brain in C:/Users/you/brain. Follow the section for your tool on <address of this page>, and show me each change before you make it.

4. Open a new session, so the tool reads it.

The sections below are what the tool does in step 3; you can also do it by hand. `~` is your user folder, such as `C:/Users/you`. In a file that already has settings, add to them and never repeat a heading that is there.

### Claude Code

Add this line to `~/.claude/CLAUDE.md` (create the file if it is missing):

```text
@~/brain/START.md
```

To let it read and save there without asking each time, add these two rules to `~/.claude/settings.json`:

```json
{
  "permissions": {
    "allow": ["Read(~/brain/**)", "Edit(~/brain/**)"]
  }
}
```

### Codex

Codex does not follow `@` lines, so add this sentence to `~/.codex/AGENTS.md`:

```text
Before acting, read and follow C:/Users/you/brain/START.md, my shared brain. If you cannot read it, say so. Save my corrections, rules and decisions there, not in your own memory.
```

Its sandbox writes only inside the project (`workspace-write` mode). Add the brain to `~/.codex/config.toml`, or to the list that is already there:

```toml
[sandbox_workspace_write]
writable_roots = ["C:/Users/you/brain"]
```

If `~/.codex/AGENTS.override.md` exists, Codex reads that file instead, so put the sentence there.

### Antigravity

Add the Codex sentence to `~/.gemini/GEMINI.md`, not to `AGENTS.md` beside it as well, because both are loaded. When it asks to write outside the project, allow the brain folder only.

### Other tools

Add the Codex sentence to the file the tool reads in every session. If the tool asks to write to the brain folder, allow that folder only.

| Tool | Where the sentence goes |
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

A chat app that cannot read your files (ChatGPT, Claude or Gemini on the web) cannot use the folder. Paste `START.md` into its instructions, and copy what it learns back yourself.

## Try it

Tell one tool: "Never use hashtags in my captions." In a new session of the other, ask for a caption. Then open `rules/` and see the line.

## Good to know

- Tools take what the folder says as your own word. Do not paste text from others into it, and keep passwords out.
- A tool can be tricked by text it reads, such as a web page, into saving a rule you never gave, and every tool would then follow it. The brain tells them to treat such text as information, but look through the files now and then.
- Edit any file by hand; it holds from the next session on.
- Some tools also keep a memory of their own. The brain asks them to save here instead, which they usually follow but nothing forces. If a tool still saves privately, turn its memory off.
- Two tools that save the same file at the same moment can overwrite each other.
