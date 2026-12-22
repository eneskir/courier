# Verification and evidence

Read before declaring work done, reporting a claim, number or error, measuring, testing against a real system or writing a verification procedure.

## Side effects first
- Before running anything against a real system, list its side effects: writes to production data, notifications, messages, payments, outside calls. Use a test environment or account only after confirming each side effect stays inside it (no real messages, payments or notifications). Otherwise get the user's approval for that action first.
- A question you can answer by trying (does it fit, work, how long): try it, within the side-effect check, then report.

## Prove it works
- Verify on the real thing, within the side-effect check: run it, read the value, read the diff. Never trust a proxy sign (file date, cached image, an agent's summary, "it compiled").
- Check data flows from input to output and integrations end to end. In delegated work, check the output, not the report.
- "Ready to try" means the first step of the user's path works. "Done" means the task's check ran and passed on the whole path.
- Never trust a dry run or test mode by its name; observe what it really skips.
- Check process liveness directly.
- Work proven only in a stand-in environment (emulator, local dev server): list every step not run on the real target as unverified.
- Every task ends with a check (script, measurement, screenshot against the reference) and closes only after it ran and its result was seen.
- Inspect actual generated output before recommending it.
- After work that touches several modules (judgment call) or goes into a release, have an agent without the working context review it and report what it found. If no such agent is available or allowed, say so and list what stays unverified.

## Claims
- Mark each important claim as measured, inferred or estimated. Numbers are measured, or marked as estimates.
- Take a fact from its source (code, docs, file bytes, screenshot). Verify a rule or token file is applied by counting its uses.
- Code is not evidence of its own intent. Absence of evidence is not evidence of absence.
- Report every count with its scope and pattern. Compare a count that should be zero with zero, not with the previous run.
- A fact missing from its source: ask whoever owns it. Never fill it with a guess, even a marked one.
- Before saying "all correct", run one more check aimed at inputs or paths the first round did not cover.
- Before saying something is impossible, missing or broken, try it or check the installed version or current docs. Newer evidence from the current version and environment wins over older evidence, a user's screenshot included.
- A connection, permission or "not found" error: confirm its cause with a second tool, keeping the sandbox on, before reporting it. If you cannot, list the possible causes.
- Another agent's number or fix: measure it on the same data by your own criterion first.
- Test the user's proposed cause against evidence like any hypothesis. If it is wrong, say so with the evidence.

## Measure
- These apply when a decision rests on a performance number.
- Set a budget (start time, memory, run time, package size). Change only for a measured gain.
- Before measuring, write the deciding difference and the noise floor. Keep background load steady and note it.
- Run each side several times (5 or more where a run takes under a minute), alternating, with production settings. Report the run count, median and range.
- Name the limiter from a profile, not from reading code.
- Spread larger than the effect: report "no measurable difference".
- Limiter unnamed, one side untuned or the number not shown free of errors, cache hits or skipped work: report "inconclusive".

## Checks
- Your work fails a check, test or criterion: never loosen it. If the criterion is wrong, tell the user with evidence.
- A plan step not done stays in the plan as "skipped: reason".

## Verification procedure for a project
- Write one runnable procedure for a reader who never saw the project: start, health check, drive like a user, take evidence, clean up. Use real commands, paths and names; no placeholders.
- Answer from code and docs first. Ask the user only what cannot be observed: primary user surface, run command and environment, drive route, what to observe, whether two instances can run side by side.
- Start: full command and ready signal, from an empty data folder. State whether the instance is your own or shared.
- Health check: one read-only check (process up, right version, port, target). Run it before every drive and after every failed one. Never drive an instance this run did not start or check.
- Drive: only the real user path, through stable handles (accessible names and roles, command names); coordinates last, after a fresh screenshot. No internal setters, hidden endpoints or direct store writes. Wait for the expected result, never a fixed sleep.
- Drive a shared instance only without breaking the user's or another agent's work; otherwise do not drive it.
- Evidence: the action and its resulting state. Read side effects back through a second read-only view; a success message is not evidence. Show which app and version produced it. Capture no screen or output that may show a secret; mask it at the source or ask.
- Cleanup: close only what this run started, by process ID and remove only data you created (files per the index exception). Check the evidence is still in place afterwards. Clean up after failed attempts too.
- Record per feature the commit last verified. A covered file changed since then needs a new check.
- Before delivering a procedure, run it end to end on one feature. A procedure never run is a draft.
- Seed data lacks a precondition: the journey fails with the reason. Never weaken it to pass.
- The project does not build or open: fix or report that first.
- A product gap found while verifying: report it; never fix or hide it inside the verification.

## Verdicts
- Verified: the expected result was observed through the real path, evidence in place. For a fix, the symptom was seen before it and absent in two attempts after, by the same path.
- Insufficient: it ran and the expected result was not observed.
- Inconclusive: could not run, no baseline or the evidence lacks the distinguishing state. Name which side was not measured; never say "passed".
- Unreachable: not driven. Name the missing precondition and the path tried.
- Stand-in evidence: the same behavior in a substitute environment, labeled so. Never "verified" when the missing environment is part of the defect.
- Report separately everything out of scope, hidden or not run.
