# Compared with other projects

Several good projects give AI tools a memory made of text files. This page helps you choose. It comes from reading each project's own page on 23 December 2026. We did not install or run any of them, so the page says what they offer, not how well they work.

| Project | What you need besides your AI tool | Made for | What it has that we don't |
|---|---|---|---|
| **One Braincell** (this one) | Nothing | A few short rules and notes that all your tools share, in every project | |
| [AvenoxBeyin](https://github.com/avenoxai/avenoxbeyin) | Python 3.11 | A full memory system with its own commands. Its page is in Turkish | Search that adds relevant notes to each message, a shortcut to save from any program, a local web page, import of old chats |
| [obsidian-second-brain](https://github.com/eugeniughelbur/obsidian-second-brain) | git and uv | An Obsidian vault that grows with every chat, 53 commands | Turning PDFs, voice memos and web pages into notes, research, undoing a whole run |
| [claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian) | Python 3.11. On Windows also WSL (Linux inside Windows), to write notes | Turning what you read into linked notes with sources | A source for every claim, recovery after an interrupted write |
| [obsidian-mind](https://github.com/breferrari/obsidian-mind) | Node 22, git and Obsidian | Keeping track of your work: meetings, people, reviews | Optional search by meaning, notes sorted and checked by scripts |
| [COG](https://github.com/huytieu/COG-second-brain) | git | Daily work with ready-made skills, 49 of them | Briefings, team reports, writing and design skills |

All of them are free and under the MIT License.

## What is different here

- **No program runs.** The others come with scripts, plugins or commands. This is five text files that your tools read. You can read all of them in about a quarter of an hour.
- **It is small.** An empty brain adds about 620 tokens to a chat.
- **You just talk.** There are no commands to learn.

Our own test results, with what failed: [evidence](evidence.md).

## When to choose another one

- **You want guarantees.** Text can only ask a tool to behave; a program can force it to. Here nothing stops a tool that ignores the rules or two tools that write to the same file at the same moment. The only undo is the history the tools keep.
- **You have thousands of notes** and want a search made for them. Here the tool looks through the files with its own search.
- **You want to collect** articles, PDFs and recordings.
- **You don't want to rely on something new.** The others have between 1,500 and 17,000 stars on GitHub and many reports from users. This one has just come out.

You can also use both. To connect the folder of notes that another project keeps, say "Connect my notes in C:/Users/you/Notes to my shared brain", with the path of that folder.

Something here is wrong or out of date? [Tell us](../../../issues/new/choose).
