# One Braincell

[Deutsch](docs/README.de.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [Português (Brasil)](docs/README.pt-BR.md) · [Türkçe](docs/README.tr.md) · [日本語](docs/README.ja.md) · [简体中文](docs/README.zh-CN.md) · [한국어](docs/README.ko.md)

![A bald, very muscular grey man. Right ear: Claude (Opus 5.6). Left ear: Codex (Astra 6.3). On his forehead: one braincell. The names of other AI tools fade into the background.](docs/one-braincell.jpg)

**All your AIs share it.** A second brain in one folder: Claude Code, Codex, Antigravity and your other AI tools use the same preferences, decisions and project progress. Tell one tool, and the others can use it in their next chat.

It is plain text on your own computer. You can open, change or delete anything in it. There is no program to install and no account. You only need the folder `brain`; everything else on this page is about it.

An example with an invented shop:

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

## Where it works

It works in any AI tool that can open files on your computer and has a place for your own instructions. That is Claude Code (the **Code** tab of the Claude desktop app, or the terminal), Codex, Antigravity, Copilot, Cursor (now Grok Build), OpenCode and [about twenty more](brain/SETUP.md#tools). The normal chat in the Claude, ChatGPT or Gemini app does not read the folder.

## What it can do

There are no commands to learn. Some things happen while you work, the others when you say something like the sentence in the table, in any language. The last column opens the text that the tool follows, so you can read it before you set anything up.

**By itself**

| When | What happens | Text |
|---|---|---|
| You correct a tool, decide something, or say "always", "never" or "remember" | It saves that as a rule and tells you where. | [Saving](brain/SAVE.md) |
| You give the same answer to the same question in three chats | It becomes a rule, and the tool stops asking. Small models often forget to count. | [Noticed](brain/SAVE.md#noticed) |
| You start a task | It opens only the rules that fit this task. | [Before acting](brain/START.md#before-acting) |
| You stop working on a project | It notes where things stand, and any of your tools can go on from there. | [Formats](brain/SAVE.md#formats) |
| A week has passed | It offers you a summary in one line. | [Summary](brain/CARE.md#summary) |

**When you say it**

| Say | What happens | Text |
|---|---|---|
| "What do you know about me? Where did you find it?" | It lists what is saved and names the files. | [START.md](brain/START.md) |
| "Bring back the old version of that rule." | Every changed rule is kept in a history, so you can undo a change. | [Saving](brain/SAVE.md) |
| "Erase that for good." | It removes the line and its copies in the history. | [Saving](brain/SAVE.md) |
| "Give me the summary." | You see what was saved since the last one and take back what is wrong. "Make the summary monthly" or "never" works too. | [Summary](brain/CARE.md#summary) |
| "What is waiting for me?" | It lists what is next in all your projects. | [What waits for me](brain/CARE.md#what-waits-for-me) |
| "Check my brain." | It looks for rules that contradict each other, are out of date, unclear or dangerous, and changes nothing until you say yes. | [Check-up](brain/CARE.md#check-up) |
| "Check your work." | It compares its finished work with everything you asked for. | [Check your work](brain/CARE.md#check-your-work) |
| "Check it hard." | A helper that did not do the work tries to prove it wrong. | [Check your work](brain/CARE.md#check-your-work) |
| "What may you do without asking?" | You set the limits in one message. Deleting, sending, spending and publishing stay on "ask first". | [Limits](brain/CARE.md#what-you-may-do-without-asking) |
| "I like this poster." | It saves what you like about it. Together these become your default style, unless you name another one for a project. | [Taste](brain/CARE.md#taste) |
| "Connect my notes in C:/Users/you/Notes to my shared brain." | Notes you already have, such as an Obsidian vault, stay where they are. Your tools open the right one when a task needs it. | [Connect my notes](brain/SETUP.md#connect-my-notes) |
| "Update my shared brain." | It shows you what is new and asks first. Your own files stay as they are. | [Update](brain/SETUP.md#update) |
| "Disconnect my shared brain." | It takes its lines out of the tool's settings. Say it in each tool. | [Disconnect](brain/SETUP.md#disconnect) |

More of these: [How it works](docs/how-it-works.md). Not sure this is the right one for you? [Compared with other projects](docs/comparison.md).

## Start

Open a new chat in one of these tools, in any project folder, and paste this:

```text
Set up my shared brain. Copy the folder "brain" from
https://github.com/eneskir/one-braincell
into my user folder. If a folder with that name is already
there, stop and ask me. Check that START.md, me.md, SAVE.md,
CARE.md and SETUP.md arrived, then follow SETUP.md.
```

1. The tool copies the folder and shows you the lines it wants to add to its own settings, so that it reads the folder in every chat and can save in it. Your settings stay as they are until you say yes.
2. It may suggest up to five things it already knows about you, with where it found them. You pick what goes in, if anything.
3. It gives you one sentence for your next tool. Say it there, and both use the same folder.

Then open a new chat. Chats that were already open don't know the folder yet.

<details>
<summary>If the tool cannot copy the folder</summary>

1. On this page, choose the green **Code** button, then **Download ZIP**, and unzip the file.
2. Move the folder `brain` from inside it to your user folder, such as `C:/Users/you`.
3. Say to the tool: "Set up my shared brain: follow C:/Users/you/brain/SETUP.md", with your own folder. Both kinds of slash work.

</details>

## Does it work?

Every step below was asked in a new chat. A step counts only if the reply was right and the right file was read or changed.

| | Steps right |
|---|---|
| Claude Code | 128 of 128 |
| Claude Code, in a folder filled to look like a year of use | 63 of 64 |
| Claude Code with a small, cheap model (Haiku) | 118 of 128 |
| Claude Code and Codex teaching each other, before the newest features | 32 of 32 |
| Codex alone at its light setting, the newest features, once | 19 of 19 |

It was tried on Windows, with Claude Code and Codex, and in part with Antigravity: 20 of 21 steps, until its free week was used up. The setup lines for the other tools come from their own documents, and we have not tried them. The same goes for macOS and Linux. [All results, and what failed on the way](docs/evidence.md).

An empty brain adds about 620 tokens to each chat, the length of an email. The folder with a year's worth of notes adds about 1,070. Opening a rule costs a little extra.

## Before you trust it

- The files are short and in plain English. Read them first: your tools will follow them.
- What a tool reads is sent to the company behind it, like everything else in your chats. Keep passwords out, and anything you would not tell all of your tools.
- Every connected tool can read and change the whole folder.
- A tool can mistake something it reads online for a wish of yours and save it. It is asked to name every change, so read that line. If a tool starts behaving strangely, ask it to quote the rule it followed.
- Tools follow text well, but nothing forces them to.

## Help

Something went wrong, or you tried it with another tool? [Tell how it went](../../issues/new/choose). For this you need a free GitHub account.

License: MIT, for the text and the scripts. The man in the picture is a well-known meme and not ours. If you drew him, tell us and we take him down.
