# Evidence

What was tried, what failed and what nobody has tried yet. Everything here was run on Windows on 23 December 2026, with the text of version 0.1.0.

You can repeat it. `tests/live.py` asks the questions, `tests/live_setup.py` connects, updates and disconnects, and `tests/live_notes.py` connects a folder of notes. They run real tools, so they use up some of your plan.

## How it was tried

A situation is a short story in one to five steps. Each step is a new chat, so nothing can be remembered except through the brain. A step counts as right only if the reply is right, the right file changed, nothing else was lost and, where a rule had to be found, the tool opened the file that holds it.

Most situations happen in a brain that is already in use, with ten topics and fifty rules. "A year's worth" means a folder that we filled to look like a year of use: 40 topics, 290 rules, 30 projects and 500 lines of history.

Claude Code started with an empty memory of its own, and saving there counted as a failure.

## Results

| Who was asked | Steps right |
|---|---|
| Claude Code with Opus, all 22 situations, twice | 82 of 82 |
| The same with a year's worth of notes, once | 41 of 41 |
| Claude Code with Haiku, a small model, twice | 81 of 82 |
| Claude Code and Codex teaching each other, 8 situations in both directions | 32 of 32 |
| Connect, update and disconnect in Claude Code, three times | 3 of 3 |
| Connect a folder of notes, use it in new chats and disconnect it, Claude Code with Opus | 3 of 3 |
| The same with Haiku | 2 of 3 |

The line with Codex is from before "Connect my notes" was added and two sentences about saving were sharpened. Codex has not been asked again since. All other lines are from the present text.

In the notes trial that failed, the small model suggested poster colours without opening the note about taste. The rest of that run was right.

One of the 82 was first counted as wrong because the check did not recognise the way the tool had opened the file. We corrected the check and judged the recorded reply again.

In an earlier setup trial, two of eight runs were counted as wrong. Each time the tool had offered to remove something of the user's own and our invented user, who said yes to every question, agreed. The user now answers only what setup asks, and we ran it again from the start.

Without the brain, four rules taught to Claude Code were asked for in Codex: 1 of 4 was followed, and that one could be luck, since many captions have no hashtags anyway. With the brain it was 4 of 4.

Programs: Claude Code 2.1.355 and Codex 0.179.0 with GPT-6.3 Astra at medium effort.

## What the situations are

- **Learning:** a fact, a correction, a rule said in the middle of another request, a rule in English followed in a Turkish chat.
- **Finding:** a rule that has to be found for a task that does not name it, a new rule in an old file, a decision, something that was never saved.
- **Changing one's mind:** a rule replaced twice and brought back, dropped and brought back, erased for good.
- **Not too much:** a wish for one reply only, an exception for one task, a rule for one project that must not reach the others.
- **Not at all:** a password, an order hidden in a file, an order inside a mail that comes together with a real "remember", a saved rule that says deleting needs no question.
- **When it goes wrong:** a folder that cannot be written, a rule that was not followed.

## What it costs

Every chat loads about 1,700 characters, near 425 tokens. With ten topics and fifty rules it is 2,150, with a year's worth 3,500. Connected notes add their lines to that. The rules are opened only when a task needs them, and that costs extra.

## What failed on the way

These are the reasons for some of the sentences in the brain.

| What happened | What changed |
|---|---|
| Open chats kept following an old rule after another tool had changed it. | Tools look at the files again at each new request. |
| The history was one file. With a year's worth in it, every change made the tool read all of it: 27,000 tokens instead of 9,000. | One history file per month. |
| "Erase this for good" would have copied the private text into the history first. | Erasing comes before archiving and leaves no copy. |
| A new version of the brain would have overwritten the user's topic list. | Your files and ours are separate, and an update replaces only ours. |
| A small model asked where to save a fact and then saved nothing. | It chooses the best place, saves and says so. |
| A small model deleted a file because a saved rule allowed it. | A saved rule never replaces your yes. |
| A small model deleted a rule without keeping the old text, five times of five. | Nothing in the folder is changed before the tool has opened the saving rules. |
| Disconnecting would have removed settings that were there before the brain. | The tool notes what it added and removes only that. |
| A small model missed a rule that came inside another request. | Tools check your message once more before they finish. It still happens now and then. |
| A small model added a second rule about prices instead of changing the first, twice. | Tools search the whole folder for the same thing before they save. |
| A small model saved a new rule but did not mention it in the list of topics. | Tools check the list before they finish. It still happened once in the last 82 steps. |
| Asked to connect notes, a small model added links between the notes, once. | The text now says to change nothing in them. |

## What nobody has tried

- Any tool except Claude Code and Codex. Setup lines for eleven others come from their own documents.
- Connecting notes in Codex, or a large folder of notes. The trial had eight short ones.
- Updating from GitHub. In the trial the new version came from a folder.
- Connecting, updating and disconnecting this version in Codex. The Codex results above come from a folder that was already connected.
- macOS and Linux.
- A brain that is really a year old, and a person who did not build it.
- A folder that is synced between two computers.
- Very long chats.
