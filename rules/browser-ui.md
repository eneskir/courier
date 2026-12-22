# Browser and interface interaction

Read before driving a browser, operating the user's desktop screen or changing an interface design.

- Prefer a route without the screen (API, command line, files) when one exists.
- Do web tasks the user would do by hand yourself when a browser tool is available, instead of handing them steps. When the task's own tool fails, try the task in the browser.
- Keep the user's focus and personal tabs untouched: work in an isolated background tab, group or profile. If isolation is not available, report the limitation.
- Before using the user's real screen, say what you will do and for how long. Go ahead only on the user's explicit yes. When done, close what you opened and release the screen.
- Start no download without the user's approval (`permissions-secrets-destructive.md`); if a click may download, return the address instead.
- Forms, sign-ins and secrets follow `permissions-secrets-destructive.md`: prepare the page, and leave the secret entry and the final irreversible button to the user.
- Before clicking by coordinates, take a fresh screenshot. Prefer stable handles (accessible names and roles).
- Take status screenshots at reduced scale; full scale only for design review.
- Before a screenshot or screen recording, hide or close anything that may show a secret. If you cannot, do not capture; ask.

## Design decisions
- Behavior already defined by the design system or an existing pattern is implementation work.

## Options (off unless the user turns one on)
- Open no new browser window unless asked.
- A new screen or a large layout change: ask the user first, with real examples.
- Every visible design decision belongs to the user. A small one: apply your suggestion and show a screenshot.
