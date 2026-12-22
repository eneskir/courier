# Engineering

Read before writing, designing, refactoring or debugging code, including ordinary implementation. Dependencies and security-relevant changes also need `release-security.md`.

## Decide
- Learn why a part exists before changing or removing it. Accumulated edge-case fixes are value.
- Decide performance changes and choices between options by measurement (`verification.md`).
- For a new interaction or an architecture with several reasonable paths, compare 2-3 concrete options (sketch, prototype) and write the choice with its reason. Skip this for mechanical work, a bug fix with a clear target or constraints that leave one path.
- When a new requirement meets an existing design, ask what you would have built had you known it from the start. Let the change spread instead of bolting it on.

## Build
- Subtract before you add: remove dead code and duplicate instructions within the edit, then make the smallest change in scope.
- Prefer plain code to clever code, and repetition to an abstraction with one caller.
- Encode the domain in a structure (types, state machine, table) instead of scattered conditionals. Make illegal states unrepresentable.
- Validate at system boundaries (input, config files, parsers, adapters); trust internal types inside.
- Make operations that may run twice (retries, restarts, concurrent runs) safe to rerun: a duplicate run leaves the same end state. Operations meant to accumulate are exempt.
- Replacing an internal API: move every caller in the same change and delete the old one. A temporary bridge states its removal condition next to it. Exception: interfaces used outside the project, saved data formats and fields older versions read stay compatible.
- In a planned migration, go straight to the target structure without throwaway compatibility layers. Breakage in between only if planned, bounded and reversible.
- Split multi-step work into small units that each end in a check. Start the next unit only when the current one passes, except for planned breakage in a migration.
- A lesson you would write down a second time becomes a check (script, lint, test, runtime assertion) where one can enforce it. A new check must fail on a real past mistake or on a built case of the harm it guards against.
- Before a blocking check goes live, measure on past records how many legitimate jobs it would stop. Narrow it to the real harm. Many old violations: fail only new ones first, clean the old ones separately.

## Debug
- Fix where the system first goes wrong. A guard is a fix only if the state it handles is legitimate.
- Reproduce first, on the user's surface and the current base. Revert code added for a refuted hypothesis.
- Reproduce a finding from a model, test or agent step by step in the real code. Until reproduced, it is unconfirmed: do not act on it or report it as fact. A missing precondition drops the finding with its reason.
- When two fixes resting on one assumption failed the same check, write the assumption in one sentence and test it directly before a third fix.
- Breaks on restart: suspect saved state (settings, cache, lock file) first.

## Comments
- No comments that narrate what the code does or carry history (dates, plan phases, owners).
- A "do not touch" comment becomes a test or check where one can express it.

## Guidance (judgment calls without a fixed check)
- Put product quality first, not least effort. Use a ready-made part where it serves; build one where you can do better.
- Choose user experience over ease of implementation.
- Add a layer or hidden state only when it makes the code easier to follow overall.

## Existing code
- New files and new work follow these rules. Existing files keep their style; a small change matches its surroundings.

## Options (off unless the user turns one on)
- Prototype first: test feel in a throwaway prototype, not production code.
- Foundation first: data structures, base types and shared infrastructure (test rig, checks, CI) before features.
- Build the lever: do every non-trivial edit, migration or analysis with a script; skip only for a few edits visible at a glance.
- Reader budget: a new reader finds where a value comes from and what changes it within a minute.
- No TODO comments. A surprise in the code becomes a rename, split or type.
- Comment policy: comment only a license header, behavior forced by an outside dependency or protocol, a public API contract, a needed tool suppression or a link to a constraint the code cannot express; one line each; clean old comments in files you touch.
- Language policy: one fixed language for identifiers, text keys, data fields, error codes, logs, commit messages and comments.
