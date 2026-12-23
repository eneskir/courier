# Security

This tool runs on your computer, uses no network and keeps its notes in a folder you own. If you find a security problem, please report it privately: open the Security tab of this repository and choose "Report a vulnerability". Please don't open a public issue for it.

Examples of what to report:

- a common key format that is written to the notes instead of being refused
- a project folder or note that makes a command run something, or read or write a file it should not
- `install` or `uninstall` changing text outside its own block

The brain folder is plain text that your AI tools follow. A tool that is tricked into saving a wrong rule there is a known limit, described in [docs/brain.md](docs/brain.md#good-to-know).

Secret detection in the handoff program is a safety net with known gaps, listed in [docs/reference.md](docs/reference.md#secrets), and git's own reading of a repository has one limit, listed [there too](docs/reference.md#checkpoints). A gap listed there is not a vulnerability.

Only the latest version on the `main` branch is supported.
