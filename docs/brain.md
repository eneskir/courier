# The brain folder

One folder of plain text that every AI tool on your computer reads and writes: your rules, your decisions, where your projects stand. Correct one tool and the others know it too. There is nothing extra to install, and it opens in any editor, Obsidian included.

Tried with Claude Code and Codex on Windows, in both directions (`dev/brain_proof.py` holds the questions). The other tools are set up from their own documents and were not tried.

## Set it up

1. Download this repository (Code, Download ZIP), unzip it and move its `brain` folder to a place you will keep, such as `C:/Users/you/brain`. Inside an Obsidian vault is fine.
2. Say this to your AI tool, with your own path:

   > Set up my shared brain: follow C:/Users/you/brain/SETUP.md

3. Answer its questions. It connects itself, suggests a few rules it already knows about you, and learns one thing about your taste from the version you pick. You choose what is saved.
4. Open a new chat, so the tool reads the brain. Then say the same sentence to your next tool.

`brain/SETUP.md` lists what each tool needs, so you can also do it by hand.

A chat app that cannot read your files (ChatGPT, Claude or Gemini on the web) cannot use the folder. Ask a connected tool for a card instead (see below).

## Things to say

You never need to open the folder. Correct a tool, or say "remember" or "from now on", and it is saved. A few more:

- "What do you know about how I write captions? Where did you find it?"
- "Bring back my old rule about prices."
- "Erase everything about my back injury for good."
- "Why did you do that? Quote the rule you read beforehand and name its file. Say if there was none."
- "Find duplicates and contradictions in my brain. Suggest fixes. Change nothing until I say yes."
- "Make me a card for ChatGPT about how I write: under 1,500 characters, with today's date and nothing private."

## What is in it

`START.md` is the only file loaded in every session, under 1,300 characters with the line that points to it, and under 2,000 with ten topics and fifty rules. Everything else is opened when a task needs it.

| File | What it holds | When it is read |
|---|---|---|
| `START.md` | how you like to work, one line per topic, when to save | every session |
| `SAVE.md` | how to save | when something is saved |
| `SETUP.md` | how to connect a tool | when you add one |
| `rules/<topic>.md` | short rules, one per line | when a task matches the topic |
| `decisions/<project>/<subject>.md` | what was decided, why, what was rejected | when it matters |
| `projects/<name>.md` | where a project stands and what is next | when you work on it |
| `history.md` | old versions of rules and decisions | when you ask about the past |

The folders appear when the first thing is saved in them. What a file says is what holds now: an old version leaves the file and goes to `history.md`, so no tool can take it for the current one.

## Good to know

- Tools take what the folder says as your own word. Do not paste text from others into it, and keep passwords out.
- Every connected tool can read the whole folder. Do not connect one that should not know what is in it.
- A tool can be tricked by text it reads, such as a web page, into saving a rule you never gave, and every tool would then follow it. The brain tells them to treat such text as information, but look through the files now and then. If a tool behaves strangely, ask it to show you the rule and where it came from.
- Edit any file by hand. A chat that is already open sees the change at its next matching task; `START.md` itself is read again in a new chat.
- Some tools also keep a memory of their own. The brain asks them to save here instead, which they usually follow but nothing forces. If a tool still saves privately, turn its memory off.
- Two tools that save in the same file at the same moment could overwrite each other. In ten tries on purpose nothing was lost, but nothing prevents it.
