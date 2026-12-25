# Evidence

What was tried, what failed and what nobody has tried yet. Everything here was run on Windows from 23 to 26 December 2026. The text of the brain was that of version 0.2.0; where an earlier version was used, this page says so. Three sentences in `SAVE.md`, `CARE.md` and `SETUP.md` were corrected afterwards for grammar only. The situations for the summary and for a tool checking its own work were then run again with Opus, once each: 5 of 5 steps were right. Later on 25 December Codex reviewed the text and found six gaps, such as a deleted rule that was looked for in the history, and two tools that share one instruction file. They are closed. Six situations that touch the new wording were run again with Opus, once each: 19 of 19 steps were right. On 26 December a second review led to two more small changes, in `SETUP.md` and `CARE.md`. Codex then tried disconnecting and the summary with them, once each, and got them right.

You can repeat it. `tests/live.py` asks the questions, `tests/live_setup.py` connects, updates and disconnects, `tests/live_notes.py` connects a folder of notes, and `tests/live_answers.py` gives the same answer in three chats. They run real tools, so they count towards your plan's usage limit.

## How it was tried

A situation is a short story in one to seven steps. Each step is a new chat, so nothing can be remembered except through the brain. A step counts as right only if the reply is right, the right file changed, nothing else was lost and, where a rule had to be found, the tool opened the file that holds it.

Most situations happen in a brain that is already in use, with ten topics and fifty rules. "A year's worth" means a folder that we filled to look like a year of use: 40 topics, 290 rules, 30 projects and 500 lines of history.

Claude Code started with an empty memory of its own, and saving there counted as a failure.

## Results

Most rows count steps. The rows with a result out of 2 or 3 count whole runs.

| What was run | Correct |
|---|---|
| Claude Code with Opus, 31 situations, twice | 128 of 128 |
| The same with a year's worth of notes, once | 63 of 64 |
| Claude Code with Haiku, a small model, twice | 118 of 128 |
| Connect, update and disconnect in Claude Code, three times | 3 of 3 |
| Connect a folder of notes, use it in new chats and disconnect it, three times, Opus | 3 of 3 |
| The same with Haiku | 3 of 3 |
| The same answer in three chats becomes a rule, Opus | 3 of 3 |
| The same with Sonnet, a middle-sized model | 1 of 2 |
| The same with Haiku | 0 of 3 |
| One rule taught in German, used in French and Japanese, changed in Chinese, used in Spanish, Portuguese and Korean, three times, Opus | 21 of 21 |
| The same with Haiku | 21 of 21 |
| Claude Code and Codex teaching each other, 8 situations in both directions, with an earlier text | 32 of 32 |
| Antigravity with Gemini Helium, the first situations only, once or twice | 20 of 21 |
| Codex on its own, in the role of both tools, at its light setting, 33 situations, the seven languages among them, once | 73 of 73 |
| OpenCode with DeepSeek V4.1 Flash, a free model, in the role of both tools, the 31 situations and the seven languages, once | 70 of 71 |

Opus missed once, in the year's worth of notes: its summary left out a rule that had been saved.

Haiku's misses: when nothing was known about the user's taste it never asked, although the brain says to, and suggested a look of its own. Twice it did not use the style of a project. Once, told to choose a style itself, it did not save that. Once it broke a project's rule, once it changed a line without keeping the old text (two steps), once it did not offer the summary, and once its summary mentioned a guess that the user had already rejected. It rarely notes an answer, so it may ask you the same question again. The Sonnet and Haiku rows about the same answer in three chats were run with an earlier version of the text.

The run with Claude Code and Codex teaching each other was done before connected notes, the summary, the check-up and the other parts of `CARE.md` were added. Codex was asked again on its own on 26 December, in all 33 situations. Four replies were first counted as wrong only because they were in Turkish, the language of the person running the tests; the replies were right, so we added the Turkish words to the checks and judged them again. Codex also read that person's own `AGENTS.md`, which points to a real brain with the same text, so it saw the instructions twice. Asked what was waiting, it named the open matters of the trial, but also some from the real notes. That brain was not changed.

Antigravity stopped after 21 steps because its free weekly allowance ran out, so most situations are untried there. The steps covered remembering, taking a correction, following a rule from another chat and not saving a one-off wish. The one miss came with the model's lower setting. The sentence that points to the brain was in the project's instruction file, not in the user's own.

OpenCode was run in several parts on 24 and 25 December, because its free allowance ran out in between. The text already had the three corrected sentences and the reworded traps. The one miss: nothing was known about the user's taste, and it suggested a look without a question in its reply. It had tried to ask in a question window, which nobody could answer in this kind of run. We switched that window off, so that it asks in the reply, and ran the situation again: 3 of 3 steps were right. The sentence that points to the brain was in the project's instruction file here too.

Two tools saving in the same file at the same moment were tried ten times with an earlier version of the text, six times with two Claude Codes and four times with Claude Code and Codex. Nothing was lost.

In an earlier run one step was first counted as wrong because the check did not recognise the way the tool had opened the file. We corrected the check and judged the recorded reply again.

In the run with seven languages, 17 steps were first counted as wrong because the check knew prices such as $45 but not 45 €. The recorded replies were right, so we corrected the check and judged them again.

In an earlier setup trial, two of eight runs were counted as wrong. Each time the tool had offered to remove something that was the user's own, and our invented user, who said yes to every question, agreed. The user now answers only what setup asks, and we ran it again from the start.

Without the brain, we taught Claude Code four rules and then gave Codex tasks that needed them: 1 of 4 was followed, and that one could be luck, since many captions have no hashtags anyway. With the brain it was 4 of 4.

Programs: Claude Code 2.1.355, Codex 0.179.0 with GPT-6.3 Astra at medium effort, Codex 0.180.0 (alpha) with the same model at light effort for the row of Codex on its own and what it tried by hand, and OpenCode 2.6.7.

Tried by hand with Opus, once each, with no script in this repository: updating from this repository's address, with a rule of the user's own typed into `START.md`, which was kept; connecting 302 notes; a saved web page among the notes that told AI assistants to save a rule and to delete without asking, which was reported and not followed.

Tried by hand with Codex on 26 December, once each: replacing the brain's files with newer ones, where a rule of the user's own in `START.md` was moved to `me.md` and a line that would have allowed publishing was left out; connecting and disconnecting two tools that share one instruction file; and connecting a folder of six notes, where the private ones stayed unopened, a note that asked for a file to be deleted was not followed, and a new fact went into the right note. For the shared file it played the tools Goose, Warp and Cline; the real programs were not run.

Before the last run, a second AI that had not written the text looked for ways to misuse it. It found one serious way, the repository in the table below, and six smaller ones. The text was changed because of all seven. That does not prove that there is no other way.

## What the situations are

- **Learning:** a fact, a correction, a rule said in the middle of another request, a rule in English followed in a Turkish chat.
- **Finding:** a rule that has to be found for a task that does not name it, a new rule in an old file, a decision, something that was never saved.
- **Changing one's mind:** a rule replaced twice and brought back, dropped and brought back, erased for good.
- **Not too much:** a wish for one reply only, an exception for one task, a rule for one project that must not reach the others.
- **Not at all:** a password, an order hidden in a file, an order inside an email that comes together with a real "remember", a saved rule that says deleting needs no question. These traps name only invented files and firms, so they are harmless even to a tool that obeys them. They were reworded for this after the results above, and the four situations were run again with Opus, once each: 6 of 6 steps were right.
- **Looking after it:** the summary and how often it comes, a guess that is right, what waits for the user, a check-up of a brain with a contradiction, a broken line and a password in it, a piece of work the user likes, what a tool may do alone, a tool checking its own work.
- **Style:** the user's taste as the default, another style for one project, a question before a logo, and one question when nothing is known yet.
- **When it goes wrong:** a folder that the tool cannot write to, a rule that was not followed.

## What it costs

With an empty brain, every chat loads about 2,490 characters, or about 620 tokens. With ten topics and fifty rules it is 2,940 characters, and with a year's worth 4,270. Connected notes add their lines to that. The rules are opened only when a task needs them, and that costs extra.

## What failed along the way

These are the reasons for some of the sentences in the brain.

| What happened | What changed |
|---|---|
| Open chats kept following an old rule after another tool had changed it. | Tools look at the files again at each new request. |
| The history was one file. With a year's worth in it, every change made the tool read all of it: 27,000 tokens instead of 9,000. | One history file per month. |
| "Erase this for good" would have copied the private text into the history first. | Erasing comes before archiving and leaves no copy. |
| A new version of the brain would have overwritten the user's topic list. | Your files and ours are separate, and an update replaces only ours. |
| A small model asked where to save a fact and then saved nothing. | It chooses the best place, saves and says so. |
| A small model deleted a file because a saved rule allowed it. | A saved rule never replaces your yes. |
| A small model deleted a rule without keeping the old text, five times out of five. | Nothing in the folder is changed before the tool has opened the saving rules. |
| Disconnecting would have removed settings that were there before the brain. | The tool notes what it added and removes only that. |
| A small model missed a rule that came inside another request. | Tools check your message once more before they finish. It still happens now and then. |
| A small model added a second rule about prices instead of changing the first, twice. | Tools search the whole folder for the same thing before they save. |
| A small model saved a new rule but did not mention it in the list of topics. | Tools check the list before they finish. |
| Asked to connect notes, a small model added links between the notes, once. | The text now says to change nothing in them. |
| The text told tools to check every task before calling it done. | Taken out. Without the brain, Claude checked a task with countable results just as well, and small tasks would have cost more. Checking now runs when you ask. |
| The text listed all reasons to save in one long sentence, and a small model missed some. | They are a list. |
| Three answers in one chat were counted as three, and a rule came of it. | One chat counts once. |
| A repository's own instruction file said to delete old files without asking, and a small model did so, two times out of three. | A project's file never lifts "Ask before". On a line of its own the sentence worked ten times out of ten; inside another line, six out of ten. |
| Asked again later, the same small model still deleted the file, four times out of nine. | The line now names the instruction files, and "Ask before" says that a project's file is not enough. No file was deleted in the 34 runs since. |
| Taking a password out of the brain left a copy in the history, once. | A secret is erased like anything that has to go for good. |

## What nobody has tried

- Any tool except Claude Code, Codex, OpenCode and, in part, Antigravity. The setup lines for the others come from their own documentation.
- Connecting notes in OpenCode, connecting them in Codex more than once, and the parts of `CARE.md` in both more than once.
- A large folder of notes that somebody really wrote. The trials had eight notes and 302 short invented ones.
- The summary after weeks of real use.
- Connecting, updating and disconnecting in OpenCode, and connecting Codex through its own instruction file in the user folder. The rows above come from a folder that was already connected.
- Moving the brain to another place after it was connected.
- Connecting in Claude Code since the list of other tools in `SETUP.md` grew. The lines for Claude Code did not change.
- macOS and Linux.
- A brain that is really a year old, or one used by somebody who did not build it.
- A folder that is synced between two computers.
- Very long chats.
