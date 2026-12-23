# Contributing

This is a small project with one maintainer, who decides what goes in. It stays a folder of text. Nothing in it runs, except the tests.

## Issues

Use one of the forms:

- **Tool report:** how it went in an AI tool that was not tried yet. These help the most.
- **Problem:** what you did, what you expected and what happened.
- **Idea:** something you would like it to do.

Replies from your tools can hold private things. Remove what you don't want to publish. If an AI tool writes the issue for you, read it before you send it.

## Pull requests

Pull requests from outside the project aren't accepted for now. If you have a fix in mind, describe it in an issue.

## Changing the brain

For the maintainer and the AI tools that help:

- Every sentence in `brain/` costs something in every chat or at every save. Add one only for a failure that was seen, with a situation in `tests/live.py` that fails without it. Try to take one out as well.
- Try a change in real tools before it goes in: `python tests/live.py --help`. Write the result in `docs/evidence.md`, failures too.
- Before a pull request: `python -B -m unittest` and `python tests/leak_scan.py`.
- Capital names in `brain/` are ours and may change in an update. Small names belong to the user, so their form must stay readable for older brains.
- No real secret, personal name, email address or local path anywhere. Use `name@example.com` and `C:/Users/you`.
- GitHub Actions are pinned to a full commit hash and get read-only permissions.
