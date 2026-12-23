# Compared with other projects

Several good projects give AI tools a memory made of text files. This page helps you choose. It comes from reading each project's own page on 23 December 2026. We did not install or run any of them, so it says what they offer, not how well it works.

| Project | What you need besides your AI tool | Made for | It has, and we don't |
|---|---|---|---|
| **Shared Second Brain** (this one) | Nothing | A few short rules and notes that all your tools share, in every project | |
| [AvenoxBeyin](https://github.com/avenoxai/avenoxbeyin) | Python 3.11 | A full memory system with its own commands. Its page is in Turkish | Search that adds fitting notes to each message, a shortcut to save from any program, a local web page, import of old chats |
| [obsidian-second-brain](https://github.com/eugeniughelbur/obsidian-second-brain) | git and uv | An Obsidian vault that grows with every chat, 53 commands | Reading PDFs, voice memos and web pages into notes, research, undo of a whole run |
| [claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian) | Python 3.11. On Windows also WSL, to write notes | Turning what you read into linked notes with sources | A source for every claim, recovery after an interrupted write |
| [obsidian-mind](https://github.com/breferrari/obsidian-mind) | Node 22, git and Obsidian | Keeping track of your work: meetings, people, reviews | Optional search by meaning, notes sorted and checked by scripts |
| [COG](https://github.com/huytieu/COG-second-brain) | git | Daily work with ready-made skills, 49 of them | Briefings, team reports, writing and design skills |

All of them are free and under the MIT license.

## What is different here

- **Nothing runs.** The others come with scripts, plugins or commands. This is five short text files that your tools read. You can read all of it in a few minutes.
- **It is small.** An empty brain adds about 580 tokens to a chat.
- **You just talk.** There are no commands to learn.
- **The results are public**, with what failed: [evidence](evidence.md).

## When to choose another one

- **You want guarantees.** Text asks a tool to behave, a program can force it. Here nothing stops a tool that ignores the rules or two tools that write to the same file at the same moment. The only undo is the history the tools keep.
- **You have thousands of notes** and want a search made for them. Here the tool looks through the files with its own search.
- **You want to collect** articles, PDFs and recordings.
- **Being new worries you.** The others have between 1,500 and 17,000 stars on GitHub and many reports from users. This one has just come out.

You can also use both: connect the folder of notes that another project keeps, by saying "Connect my notes in" and the folder.

Something here is wrong or out of date? [Tell us](../../../issues/new/choose).
