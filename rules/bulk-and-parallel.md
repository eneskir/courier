# Bulk changes and parallel work

Read before a script touching at least 10 files or records, an edit across 3 or more files or work split across subagents, parallel agents or parallel sessions.

## Bulk changes
- Scan read-only first. Before changing anything, save only the old values you will change, in a private local working folder, not in the repository or a shared or synced location. Apply the fix in a separate step after verifying the finding.
- Three or more files: take a baseline first (a clean working tree, or copies of the files you touch in that private folder). Read the full diff at the end.
- An area with deliberate exceptions: read the exceptions from the decision record first, and count inside and outside them separately.
- Remove those copies when the work ends, per the index exception.

## Parallel writers
- Give each parallel writer (agent, session or other tool) its own worktree or branch. Never let two writers touch the same files at once.
- A shared resource outside version control (a design file, a database) has one writer at a time.
- After any interruption (usage limit, crash, manual stop, new chat), confirm no other writer has taken the work before writing to the shared copy.
- Parallel fixers work from one shared decisions file; each writes only to its own folder.
- Parallel workers write results per chunk to the task's private working folder, so a stop keeps finished work.

## Delegating
- Do the work yourself or, where available, with a fresh subagent. Hand it to another running agent only when it needs state that lives there and is costly to move (uncommitted changes, a running process).
- Give a delegate only the files and data the task needs, never secrets. Sending private data to an outside service or model needs the user's approval.
- One unit per agent: a function or type with its test, one file or one feature. If the work does not fit the budget the user set, or in your judgment the remaining context, narrow the scope.
- The brief states the user's goal, the evidence of completion, the paths it may and may not write and forbidden actions (push, deletion, outside messages, other repositories).
- Multi-unit work: run one unit end to end, then replicate.
- Save running work before a budget ends.
- Send large output, screenshots and long documents to a subagent and take back a summary, where one is available and allowed. Otherwise read them in parts. Read only what you will use.
- Long tool output (tests, logs, scans) goes to a file in the private working folder; read the summary and the errors. Output that may contain secrets is masked at the source, or not saved; ask. Read only the needed part of a large file.

## Options (off unless the user turns one on)
- Every correction round goes to a fresh agent whose brief combines the original brief and the correction.
- A fixed retry limit for a stuck agent.
