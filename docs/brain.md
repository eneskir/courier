# The brain folder

What each file in the brain folder is for, and what to know before you rely on it. To set it up, follow the [README](../README.md).

`brain/SETUP.md` lists what each tool needs, so you can also connect a tool by hand. The folder opens in any editor, and it may be inside an Obsidian vault. A chat that was open during the setup does not have the brain yet; open a new one.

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
