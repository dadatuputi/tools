# tools

Three things that follow me from machine to machine: a shell setup (zsh, tmux
and the oh-my-posh prompt, for Debian, including Proxmox hosts, and macOS with
iTerm2), agent skills, and a charter for agents. Each stands alone.

## Agent charter

[`charter/`](charter/) holds the principles every agent working for me reads
first: [the charter](charter/CHARTER.md) (C1 to C12) and its
[zero trust principles](charter/ZERO-TRUST.md) (ZT1 to ZT12). A project points
to it with one line in its `AGENTS.md` and keeps only its own rules.

[STANDARDS.md](STANDARDS.md) holds the explicit rules every project shares: names, version numbers and skills.

## Shell setup

| File | Linked to | What it is |
|---|---|---|
| `.zshrc` | `~/.zshrc` | Shared zsh config (no framework: plain zsh + optional plugins) |
| `.zshrc.local.example` | copy to `~/.zshrc.local` | Per-machine settings, never committed |
| `.tmux.conf` | `~/.tmux.conf` | tmux config, plugins via TPM |
| `oh-my-posh/atomic.omp.json` | `~/.config/oh-my-posh/atomic.omp.json` | Prompt theme (upstream atomic, right-hand block removed) |
| `.vimrc` | `~/.vimrc` | Minimal vim settings |

### Install

```bash
git clone <this repository's URL> ~/.local/share/tools
~/.local/share/tools/install.sh --packages --posh
chsh -s "$(command -v zsh)"   # if zsh is not already the login shell
```

`install.sh` symlinks the files above into `$HOME` and moves anything already
there to `<file>.bak.<timestamp>`. Re-running it is safe. To update a machine:
`git -C ~/.local/share/tools pull`, then open a new shell (or `prefix + r` in
tmux).

This repository used to be called `linuxenv`. A machine that cloned it to
`~/.local/share/linuxenv` keeps working: GitHub redirects the old address, and
`install.sh` links from wherever the clone lives.

The prompt needs a Nerd Font in the terminal. iTerm2 uses MesloLGS NF:
https://github.com/romkatv/powerlevel10k#meslo-nerd-font-patched-for-powerlevel10k

`--packages` installs what [`install.sh`](install.sh) lists (apt or Homebrew).
`zoxide` is optional and picked up if installed. If `en_US.UTF-8` is missing on
Debian (`locale -a`), enable it with `dpkg-reconfigure locales`.

See [ZSH.md](ZSH.md) and [TMUX.md](TMUX.md).

## Skills

The skills follow the open [Agent Skills](https://agentskills.io) format, so any
agent that reads it can use them. Claude Code installs them as plugins (below).
Codex and Gemini CLI read `~/.agents/skills`; link the ones you want there:

```bash
mkdir -p ~/.agents/skills
ln -s ~/.local/share/tools/plugins/issue/skills/issue ~/.agents/skills/
```

## Claude Code plugins

The repository is also a Claude Code plugin marketplace
([`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json)). Each
plugin lives in its own folder under [`plugins/`](plugins/).

| Plugin | Command | What it does |
|---|---|---|
| [`issue`](plugins/issue/skills/issue/SKILL.md) | `/issue:issue` | Turns one bug, feature, task, docs gap, decision or incident into one issue on the project's own tracker (GitHub, GitLab, Forgejo or Gitea). It reads the code and the tracker first, asks only what the user alone knows, and files nothing until the user approves the exact draft. |
| [`marathon`](plugins/marathon/skills/marathon/SKILL.md) | `/marathon:marathon` | Works through a backlog while you are away. It asks everything once before you leave, tries one real item end to end, then keeps going until the work or the time runs out. It parks only blocked steps, grants no permission, and ends with one short report. Sleep mode stops its phone alerts after the first hour. |
| [`scanned-mail`](plugins/scanned-mail/skills/process-scanned-mail/SKILL.md) | `/scanned-mail:process-scanned-mail` | Splits each scanner PDF of paper mail into its documents, files them into your records tree by its own naming rules (from an optional `_Mail Profile.md`), verifies every copy against the scan, logs the run, clears the scans folder and routes deadlines. It finds the scans folder itself, or asks. Needs poppler, `qpdf`, `ocrmypdf` and Python `pikepdf`. |

### Install

From the clone made above (or any clone of this repository):

```bash
claude plugin marketplace add ~/.local/share/tools
claude plugin install issue@tools
```

Inside a session, the same commands start with `/plugin`. To update, pull the
clone, then run `claude plugin marketplace update tools` and
`claude plugin update issue@tools`. Remove a plugin with
`claude plugin uninstall issue@tools`.

### Add a plugin

1. Create `plugins/<name>/.claude-plugin/plugin.json` with at least `name`.
2. Put each skill in `plugins/<name>/skills/<skill>/SKILL.md`, with any
   scripts beside it. Follow the [Skills standard](STANDARDS.md#skills),
   and no tool that only one agent has without saying what others do instead.
3. List the plugin in `.claude-plugin/marketplace.json`.
4. Run `claude plugin validate .`, `claude plugin validate plugins/<name>` and
   `agentskills validate plugins/<name>/skills/<skill>` (from `pip install
   skills-ref`). The `check` workflow runs all three.

Plugin names must not start with `claude-` or `anthropic-`. Nothing here may
hold personal data, hostnames, home paths or secrets: the repository is public.
