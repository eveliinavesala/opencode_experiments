# Attribution setup

This directory contains the two files used by the experiment:

- `AGENTS.md` — persistent OpenCode instructions defining truthful attribution.
- `git-hooks/prepare-commit-msg` — automatic lookup and insertion of the model
  trailer when OpenCode creates a commit.

## Reasoning

Instructions alone are easy to forget and can encourage a model to guess its
own identifier. A Git hook is deterministic, but it needs a trustworthy source
for the model name. OpenCode already exposes the session's selected model via
its API and provides `OPENCODE_SESSION_ID` to shell commands.

Combining these mechanisms avoids hard-coded model names and per-session
storage files. The hook queries existing session state at commit time and never
writes session IDs into commits.

The workflow deliberately requires committing before a model switch. This is a
practical alternative to recording every individual model request. It does not
solve attribution for routing plugins or subagents that silently use different
models.

Truthfulness is more important than producing a trailer. If a local model only
prints code without writing it through tools, another agent must not commit
that text and credit the local model. Likewise, a message-only amend does not
make its current model a code contributor.

## Hook behavior

For an ordinary OpenCode commit, the hook:

1. Exits when `OPENCODE_SESSION_ID` is absent, so manual commits are untouched.
2. Exits when `opencode` or `jq` is unavailable.
3. Queries `/api/session/$OPENCODE_SESSION_ID` through `opencode api`.
4. Extracts `data.model.providerID` and `data.model.id`.
5. Adds `Co-authored-by: provider/model <opencode-agent[bot]@users.noreply.github.com>`.
6. Skips the addition only when that exact trailer already exists.

For an amend or reused commit message, Git supplies `commit` as the hook's
second argument and the original commit ID as the third. The hook compares the
staged content with that original commit. No content difference means no new
attribution; a real content change allows the current model to be added while
retaining earlier trailers.

## Installation

Review and merge `AGENTS.md` with any existing global instructions rather than
blindly overwriting them. The expected destination is:

```text
~/.config/opencode/AGENTS.md
```

Install the hook in a global hooks directory and make it executable:

```sh
mkdir -p ~/.config/opencode/git-hooks
cp setup/git-hooks/prepare-commit-msg ~/.config/opencode/git-hooks/prepare-commit-msg
chmod +x ~/.config/opencode/git-hooks/prepare-commit-msg
git config --global core.hooksPath "$HOME/.config/opencode/git-hooks"
```

**Warning:** a global `core.hooksPath` replaces normal repository-local hook
discovery. Review existing `.git/hooks` configuration before enabling it.

## Verification

After a test commit:

```sh
git log -1 --format=full
```

Confirm that the human author and committer are preserved, the model matches
the current session, the trailer occurs once per contributing model, and no
session identifier appears. If lookup fails, leave the attribution absent and
report the failure.
