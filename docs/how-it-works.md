# How it works

Your tools read two short files at the start of every chat. These say where your rules are, when to open them and when to save something new. There is nothing else to it: the text does all the work.

## The files

Files with names in capitals belong to the brain, and an update replaces them. Files with names in small letters are yours, and an update never replaces them.

| File | What it holds | When a tool reads it |
|---|---|---|
| `START.md` | how to use the brain | in every chat |
| `me.md` | what is true everywhere, and one line per topic | in every chat |
| `SAVE.md` | how to save | when it saves something |
| `CARE.md` | the summary, the check-up, your taste, what a tool may do alone, checking its work | when you ask for one of them, and before visual work if it does not know your taste yet |
| `SETUP.md` | how to connect tools and notes, update, move and disconnect | when you ask for it |
| `rules/<topic>.md` | your rules and facts for one kind of work | when a task fits the topic |
| `projects/<name>.md` | where a project stands, what is next, its decisions and its own rules | when you work on it |
| `history/<month>.md` | what was added, changed or dropped, with the old wording | when you ask about the past, and for the summary |
| `noticed.md` | answers and guesses that are not rules yet | when you answer a question, and for the summary |
| `connections.md` | which tools are connected, and what was added to their settings | when you move or disconnect |

The folders appear when the first thing is saved in them. The files open in any text editor, and the brain folder can be inside an Obsidian vault.

## Notes you already have

Say "Connect my notes to my shared brain" and name the folder. Nothing is copied. `me.md` gets one line per note or folder that says when to open it, so each fact is still kept in one place, your notes. New facts about you go into those notes, and rules for your tools go into the brain. Notes you call private are opened only to answer you, provided the tool follows the text.

## What counts

What a rules file or a project file says is what counts now. An old rule leaves the file and moves to `history/`, so that a tool does not take it for the current one.

What you ask in a chat comes first. Then come a project's own instruction files, then the brain. There are two exceptions. Tools are told that a project's files do not cancel the rule to ask before deleting, sending, spending or publishing, and that they do not decide what is saved in the brain.

## The summary

Once a week, at the end of a reply, a tool asks in one line whether you want a summary. The summary lists what was saved, changed and dropped, what your tools have guessed about you, and what is next in each project. You answer by number. Nothing runs in the background: the offer comes when you chat. "Every two weeks", "monthly" and "never" work as well.

## From an answer to a rule

- **Answers:** when you answer a question that could come up again, the tool notes it. The third chat with the same answer makes it a rule, and the tool tells you. A different answer starts the count again. All your answers in one chat count once. This never applies to permissions, such as permission to delete, send, spend, publish, install or change settings.
- **Guesses:** when a tool sees the same habit twice and you never mentioned it, it notes a guess in `noticed.md`, which you can open at any time. It is told to note nothing about health, money, beliefs or other people. You see the guess in the next summary. If you say yes, it becomes a rule; if you say no, it is not suggested again.

## Checking

- **"Check my shared brain"** looks at the folder and at the instruction files that the tool loads for you: broken lines, contradictions, old or unclear rules, rules that every chat loads for no reason, passwords and dangerous permissions. You get at most ten findings, each with a suggested new wording, and choose by number.
- **"Check your work"** makes the tool go through its finished work point by point and correct what is wrong. **"Check it hard"** gives the work to a helper that did not do it and has it look for faults it can demonstrate. A tool without helpers says so and does this itself. Both cost extra, so they run only when you ask. "Always check my price quotes" makes the first check automatic for price quotes only.

## More things to say

- "Remember: I take calls only on Tuesdays."
- "On Atlas, buttons have square corners. Only there."
- "I am stopping for today. The calendar page is done, the payment page is next."
- "Why did you do that? Quote the rule you read beforehand and name its file. Say if there was none."
- "Find duplicates and contradictions in my brain. Suggest fixes. Change nothing until I say yes."
- "I like this poster." The list of what you like starts empty and grows with the work you show. It is your default style: tools use it without asking and say so in one line. If you name another style for one project, it applies there only. A tool asks first only before a logo, a brand identity or a whole site, and once at the very beginning, when it does not yet know anything you like.
- "Learn my taste: write three versions of this caption. I will pick one. Tell me the rule you see in my pick, and save it only if I agree."
- "Make me a card for ChatGPT about how I write: under 1,500 characters, with today's date and nothing private."

The last one is for chats that cannot open files on your computer: the normal chat of ChatGPT, Claude or Gemini, on the web or in their apps. They cannot use the folder itself.

## Good to know

- **Changing files by hand** is fine. An open chat sees the change at its next task that needs the file. Changes to `me.md` and `START.md` take effect only in a new chat.
- **A tool's own memory** can disagree with the brain. The brain asks tools to save in the folder instead, and they usually do. If one still saves in its own memory, you may be able to turn that memory off in its settings. Check first what happens to what it already holds.
- **Two tools at once** can save without losing anything as long as they change different files. In the same file at the same second, one could overwrite the other. We tried to make this happen ten times and nothing was lost, but nothing guarantees that.
- **Several computers:** the folder can be in a synced place such as OneDrive or iCloud Drive. We have not tried this. If the sync leaves a second copy of a file, the tools should show you the difference before they save.
- **A shared computer account** means shared rules. Don't connect tools there that others use too.
- **"Erase for good"** removes what you named from the whole folder, its history too. Old chats, backups and synced copies may still hold what you erased.
- **After you move the folder,** say "Set up my shared brain: follow C:/Users/you/brain/SETUP.md", with the new path. The tool then corrects the path wherever the brain was connected and names the tools whose files it could not change.
