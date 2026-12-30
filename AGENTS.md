# Notes for coding agents

Read the charter first: https://github.com/dadatuputi/tools/blob/main/charter/CHARTER.md (past work reviewed: v1.2.1)

Then [STANDARDS.md](STANDARDS.md): how to name commits, pull requests and issues, how to number releases, and how to write skills.

## Cleanup in this repository

The rows of the charter's Hygiene section that apply here (C6):

- **Branches:** GitHub's "Automatically delete head branches" setting, which is on. The owner keeps it on.
- **Scratch files and worktrees:** kept outside the checkout and removed by whoever made them, when the task ends.
- **`install.sh` backups** (`*.bak.<timestamp>` in `$HOME`): the user's own files, kept until that user removes them.
