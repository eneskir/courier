# One Braincell

[Deutsch](docs/README.de.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [Português (Brasil)](docs/README.pt-BR.md) · [Türkçe](docs/README.tr.md) · [日本語](docs/README.ja.md) · [简体中文](docs/README.zh-CN.md) · [한국어](docs/README.ko.md)

![A bald, very muscular grey man. Right ear: Claude (Opus 5.6). Left ear: Codex (Astra 6.3). On his forehead: one braincell. The names of other AI tools fade into the background.](docs/one-braincell.jpg)

**All your AIs share it.** A second brain in one folder: Claude Code, Codex, Antigravity and your other AI tools work from the same preferences, decisions and project notes. What one tool saves there, the others can use in their next chat.

It is plain text on your own computer. What a tool reads from it goes to the company behind that tool, like the rest of your chat. You can open, change or delete anything in it. Besides the AI tools you already use, there is no program to install and no account. You only need the folder `brain`; the other files here explain it or test it. "Shared brain" below means this folder: shared between your tools, not with other people.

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
> A linen tote for market mornings and bookshop afternoons.  
> ↳ $32

## Where it works

It is made for any AI tool that can open files on your computer and has a place for your own instructions. That includes Claude Code (the **Code** tab of the Claude desktop app, or the terminal), Codex, Antigravity, Copilot CLI, Cursor (now Grok Build), OpenCode and [about twenty more](brain/SETUP.md#tools). So far it has been [tried in Claude Code, Codex and OpenCode, and in part in Antigravity](#does-it-work). The normal chat in the Claude, ChatGPT or Gemini app does not read the folder.

## What it can do

There are no commands to learn. Some things happen in a chat without you asking; nothing runs in the background. Others happen when you say something like the sentences in the second table, in any language. The links in the last column open the text that the tool follows, so you can read it before you set anything up.

**By itself**

| When | What happens | Text |
|---|---|---|
| You correct something you would otherwise have to repeat, decide something, or say "always", "never" or "remember" | It saves that as a rule and tells you where. | [Saving](brain/SAVE.md) |
| You give the same answer to the same question in three chats | It becomes a rule, and the tool stops asking. Permissions never become rules this way. Smaller models often forget to count. | [Noticed](brain/SAVE.md#noticed) |
| You start a task | It opens only the rules that fit the task. | [Before acting](brain/START.md#before-acting) |
| A tool sees the same habit of yours twice | It notes a guess in `noticed.md` and asks you about it in the next summary. It is not a rule until you say yes. It is told to note nothing about health, money, beliefs or other people. | [Noticed](brain/SAVE.md#noticed) |
| You say that you are stopping work on a project | It notes where things stand, and any of your tools can pick up from there. | [Formats](brain/SAVE.md#formats) |
| A week has passed | It asks, in one line, whether you want a summary. | [Summary](brain/CARE.md#summary) |

**When you say it**

| Say | What happens | Text |
|---|---|---|
| "What do you know about me? Where did you find it?" | It lists what is saved and names the files. | [START.md](brain/START.md) |
| "Bring back the old version of that rule." | It puts the old wording back. The history keeps the old wording of every changed rule. | [Saving](brain/SAVE.md) |
| "Erase that rule from my shared brain for good." | It removes the rule and its copies in the history. This cannot be undone. Old chats, backups and synced copies may still have it. If it was a password, change it. | [Saving](brain/SAVE.md) |
| "Give me the summary." | You see what was saved since the last one and take back what is wrong. You can also say "Make the summary monthly" or "Never offer me a summary". | [Summary](brain/CARE.md#summary) |
| "What is waiting for me?" | It lists what is next in all your projects. | [What waits for me](brain/CARE.md#what-waits-for-me) |
| "Check my shared brain." | It looks for rules that contradict each other or are out of date, unclear or dangerous. It changes nothing until you say yes. | [Check-up](brain/CARE.md#check-up) |
| "Check your work." | It compares its finished work with everything you asked for and corrects what is wrong. | [Check your work](brain/CARE.md#check-your-work) |
| "Check it hard." | A helper that did not do the work looks for mistakes in it. A tool without helpers does this itself. | [Check your work](brain/CARE.md#check-your-work) |
| "What may you do without asking?" | You set the limits in one message. Deleting, sending, spending and publishing stay on "ask first". This is an instruction to the tool, not a lock. | [Limits](brain/CARE.md#what-you-may-do-without-asking) |
| "I like this poster." | It saves what you like about it. Over time this becomes your default style, which your tools use unless you name another one for a project. | [Taste](brain/CARE.md#taste) |
| "Connect my notes in C:/Users/you/Notes to my shared brain." | Notes you already have, such as an Obsidian vault, stay where they are. Your tools open the right one when a task needs it, and may add new facts about you to it. Before connecting, the tool asks which notes are private. It may still open those when it needs them to answer you. | [Connect my notes](brain/SETUP.md#connect-my-notes) |
| "Update my shared brain." | It shows you what is new and asks first. Only the four files with names in capitals, such as `START.md`, are replaced. | [Update](brain/SETUP.md#update) |
| "Disconnect my shared brain." | The tool removes the lines it added to its own settings. The folder stays. Say this in each tool. | [Disconnect](brain/SETUP.md#disconnect) |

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

1. The tool copies the folder and shows you the lines it wants to add to its own settings, so that it reads the folder in every chat and can save in it, usually without asking each time. Your settings stay as they are until you say yes.
2. It may suggest up to five rules from its own memory and from the personal instructions you gave it, and say where it found each one. You pick what goes in, if anything.
3. It gives you one sentence for your next tool. Paste it there, and both tools will use the same folder.

Then open a new chat. Chats that were already open don't know about the folder yet.

<details>
<summary>If the tool cannot copy the folder</summary>

1. On this page, choose the green **Code** button, then **Download ZIP**, and unzip the file.
2. Move the folder `brain` from the unzipped folder to your user folder, such as `C:/Users/you`. If a folder with that name is already there, stop: replacing it would overwrite what you saved.
3. Say to the tool: "Set up my shared brain: follow C:/Users/you/brain/SETUP.md", with the path of your own user folder. Both / and \ work.

</details>

## Does it work?

We tested it with short example situations that we wrote ourselves. Each step is one request in a new chat, and it counts only if the reply was right and the right file was read or changed.

| | Correct steps |
|---|---|
| Claude Code with a large model (Opus) | 128 of 128 |
| The same, with a folder filled to look like a year of use | 63 of 64 |
| Claude Code with a small, low-cost model (Haiku) | 118 of 128 |
| Claude Code and Codex teaching each other, before the newest features | 32 of 32 |
| Codex alone at its light setting, the newest features, once | 19 of 19 |
| OpenCode with a free model (DeepSeek V4.1 Flash), every situation, once | 70 of 71 |

It was tried on Windows, with Claude Code, Codex and OpenCode, and in part with Antigravity: 20 of 21 steps, until its free weekly allowance ran out. The setup lines for the other tools come from their own documentation, and we have not tried them. In OpenCode we have tried only daily use, not the setup, and in Codex the setup only in part. We have not tried macOS or Linux either. [All results, and what failed along the way](docs/evidence.md).

An empty brain adds about 620 tokens to each chat, roughly as much text as a long email. A token is a small piece of text, about four characters. The folder with a year's worth of notes adds about 1,070. Opening a rule costs a little extra.

## Before you trust it

- The files are short and in plain English. Read them first: your tools will follow them.
- What a tool reads is sent to the company behind it, like everything else in your chats. Keep out passwords and anything you would not tell all of your tools.
- Every connected tool can read and change the whole folder.
- A tool can mistake something it reads online for an instruction from you and save it. The brain tells it to name every rule it saves or changes, so read that line. Answers and guesses that are not rules yet go into `noticed.md` without a message. If a tool starts behaving strangely, ask it to quote the rule it followed.
- Tools follow text well, but nothing forces them to. That includes the rule to ask before deleting, sending, spending or publishing, so keep your tool's own permission prompts on and keep backups.

## Help

Something went wrong, or you tried it with another tool? [Tell us how it went](../../issues/new/choose). You need a free GitHub account for this, and everyone can read what you write there.

One Braincell is an independent project. The companies whose tools are named here or in the picture did not make it and do not support it, and a name in the picture does not mean that the tool was tried.

MIT License, for the text and the scripts. The man in the picture is from a well-known meme and is not ours. If you drew him, tell us and we will take the picture down.
