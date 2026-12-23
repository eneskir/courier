# Shared Second Brain

One folder of plain text. Every AI tool on your computer reads and writes it.

Tell one tool. They all remember.

Your preferences, decisions and project notes live in that folder, and each tool you connect can use what the others saved there. You can read, edit or erase anything in it. No extra software is needed.

> **You, to Claude Code:** Fix this caption: "Linen apron, $45. Two pockets." I always put the price on its own line with a little ↳ before it.
>
> **Claude Code:**  
> Linen apron. Two pockets.  
> ↳ $45
>
> I saved your price rule in `rules/captions.md`.
>
> **You, to Codex, in a new chat:** Write a caption for my $32 linen tote.
>
> **Codex:**  
> A linen tote for market mornings and bookstore afternoons.  
> ↳ $32

(Real answers, shortened.)

## Start

1. Download this repository (Code, Download ZIP), unzip it and move the `brain` folder to a place you will keep.
2. Say this to your AI tool, with your own path:

   > Set up my shared brain: follow C:/Users/you/brain/SETUP.md

3. Answer up to three questions. You choose what to share. The first tool also writes three versions of a small text. Pick your favorite to teach it your taste.
4. Say the same sentence to your next tool.

Claude Code and Codex needed 40 to 80 seconds each, not counting the time you take to answer.

## Things to say

Correct a tool as usual. It saves the corrections that should apply again. You can also say:

- "What do you know about how I write captions? Where did you find it?"
- "Why did you do that? Quote the rule you read beforehand and name its file. Say if there was none."
- "Bring back my old rule about prices."
- "Erase everything about my back injury for good."

More of these, and what each file in the folder is for: [docs/brain.md](docs/brain.md).

## What it costs

An empty brain adds about 1,230 characters of instructions at the start of each session. With ten topics and fifty rules it is about 1,920. The rules themselves are opened only when a task needs them.

## What was tested

Claude Code and Codex on Windows, each teaching the other, every step in a new session.

| | With the brain | Without it |
|---|---|---|
| 5 situations, 14 steps | 14 of 14 | 3 of 14 |
| All 16 situations, 58 steps | 58 of 58 | not run |

The situations include a correction, a changed mind, a rule that has to be found for a task that does not name it, a password (which must not be saved), an order planted in a file and a folder that cannot be written.

`dev/brain_proof.py` holds the questions, so you can run them yourself. Setup lines for eleven other tools, Antigravity, Copilot and Cursor among them, come from their own documents and are untested. So are macOS and Linux.

## Before you trust it

- Every connected tool can read and change the whole folder. Keep passwords out, and anything you would not share with all of them.
- A tool can mistake something it reads online for an order from you and save it as a rule. If a tool starts behaving strangely, ask it to show you the rule and where it came from.
- Tools follow text well, but nothing forces them to.

## Handing over unfinished work

The repository also holds `courier`, an older, optional program that passes a coding session from one tool to the next and says whether the project changed since. It needs Python and has its own guide: [docs/handoff.md](docs/handoff.md).

## Help

Tried it with a tool that is not Claude Code or Codex? Open a tool report under Issues and tell how it went. These help the most.

License: MIT.
