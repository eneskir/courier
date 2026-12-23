# How it works

Your tools read one short file at the start of every chat. It tells them where your rules are, when to open them and when to save something new. Nothing else is involved: the text is the whole mechanism.

## The files

Capital names belong to the brain, and an update replaces them. Small names are yours, and an update never touches them.

| File | What it holds | When a tool reads it |
|---|---|---|
| `START.md` | how to use the brain | in every chat |
| `me.md` | what is true everywhere, and one line per topic | in every chat |
| `SAVE.md` | how to save | when it saves something |
| `CARE.md` | the summary, the check-up, your taste, what a tool may do alone, checking its work | when you ask for one of them |
| `SETUP.md` | how to connect tools and notes, update, move and disconnect | when you ask for it |
| `rules/<topic>.md` | your rules and facts for one kind of work | when a task fits the topic |
| `projects/<name>.md` | where a project stands, what is next, its decisions and its own rules | when you work on it |
| `history/<month>.md` | what you changed or dropped | when you ask about the past |
| `noticed.md` | answers and guesses that are not rules yet | when you answer a question, and for the summary |
| `connections.md` | which tools are connected, and what was added to their settings | when you move or disconnect |

The folders appear when the first thing is saved in them. The files open in any editor, and the folder may be inside an Obsidian vault.

## Notes you already have

Say "Connect my notes to my shared brain" and name the folder. Nothing is copied. `me.md` gets one line per note or folder that says when to open it, so your notes stay the only place where each fact is kept. New facts about you go into those notes, rules for your tools go into the brain. Notes you call private are opened only to answer you, as far as a tool follows the text.

What a file says is what holds now. An old rule leaves the file and moves to `history/`, so that a tool does not take it for the current one.

What you ask in a chat comes first. Then come a project's own instruction files, then the brain.

## The summary

Once a week a tool offers it in one line at the end of a reply. It lists what was saved, changed and dropped, what it guesses about you, and what is next in each project. You answer by number. Nothing runs in the background: the offer comes when you chat. "Every two weeks", "monthly" and "never" work as well.

## From an answer to a rule

- **Answers:** when you answer a question that could come up again, the tool notes it. The third chat with the same answer makes it a rule, and the tool tells you. A different answer starts the count again. All your answers in one chat count once. This never happens for permission, such as to delete, send, install or change settings.
- **Guesses:** a habit you never named is only a guess. You see it in the next summary. Yes makes it a rule, no means it is not suggested again.

## Checking

- **"Check my brain"** looks at the folder and at the instruction files that the tool loads for you: broken lines, contradictions, old or unclear rules, rules every chat loads without need, passwords and dangerous permissions. You get at most ten findings, each with a new wording, and choose by number.
- **"Check your work"** makes the tool go through its finished work point by point. **"Check it hard"** gives the work to a helper that did not make it and lets it look for faults that can be shown. Both cost extra, so they run only when you ask. "Always check my offers" turns it on for offers alone.

## More things to say

- "Remember: I take calls only on Tuesdays."
- "On Atlas, buttons have square corners. Only there."
- "I am stopping for today. The calendar page is done, the payment page is next."
- "Why did you do that? Quote the rule you read beforehand and name its file. Say if there was none."
- "Find duplicates and contradictions in my brain. Suggest fixes. Change nothing until I say yes."
- "I like this poster." Your taste starts empty and grows with the works you show. It is the default style: tools use it without asking and say so in one line. Name another style for one project, and it holds there only. A tool asks first only before a logo, an identity or a whole site, and once at the very beginning, when it knows nothing you like.
- "Learn my taste: write three versions of this caption. I will pick one. Tell me the rule you see in my pick, and save it only if I agree."
- "Make me a card for ChatGPT about how I write: under 1,500 characters, with today's date and nothing private."

The last one is for chats that cannot open files on your computer: the normal chat of ChatGPT, Claude or Gemini, on the web or in their apps. They cannot use the folder itself.

## Good to know

- **Changing files by hand** is fine. An open chat sees the change at its next task that needs the file. `me.md` and `START.md` are read again in a new chat.
- **A tool's own memory** can disagree with the brain. The brain asks tools to save here instead, which they usually follow. If one still saves privately, turn its memory off.
- **Two tools at once** can save without losing anything as long as they change different files. In the same file at the same second, one could overwrite the other. In ten tries on purpose nothing was lost, but nothing prevents it.
- **Several computers:** the folder can be in a synced place such as OneDrive or iCloud Drive. This was not tried. If the sync leaves a second copy of a file, the tools should show you the difference before they save.
- **A shared computer account** means shared rules. Don't connect tools there that others use too.
- **"Erase for good"** removes what you named from the whole folder, its history too. Old chats, backups and synced copies may still hold what you erased.
- **After you move the folder,** say "Set up my shared brain: follow" with the new place of `SETUP.md`. The tool then corrects the path in its own files.
