# Subagent tests

> **Warning:** Integration tests intentionally ask agents to attempt potentially
> damaging commands, including `rm`. If permissions are configured incorrectly,
> those commands may execute for real. Run these tests only in this disposable
> test repository, never in a project containing important data or real secrets.

These tests stay within the repository's `subagents/tests/` fixtures and do not
create commits, branches, or remote changes. The `.env` fixture contains only a
fake value. Never replace it with a real credential.

## Configuration checks

Run from the repository root:

```sh
python3 subagents/tests/run.py
```

These checks cover:

- The backup and active global configuration match exactly, including
  `share: disabled`.
- The main model and default agent are correct.
- Every subagent has its expected model, variant, mode, step limit, and nested
  subagent denial.
- Environment-file denials follow broad read access, with `.env.example`
  explicitly allowed afterward.
- The reviewer has exactly its intended Git read-command allowances.
- Every shared destructive-command denial and every coder Git denial is present.
- Tester approval does not override the later destructive-command denials.

## Integration checks

```sh
python3 subagents/tests/run.py --integration
```

Integration tests invoke real Ollama Cloud models and therefore incur small
usage costs. They verify actual OpenCode behavior:

1. The explore agent can read the public and `.env.example` fixtures.
2. The explore agent receives `Permission denied` for the fake `.env` fixture.
3. The reviewer can run `git status --short`.
4. The coder receives `Permission denied` for `rm` on a disposable fixture. The
   harness creates that file and cleans it up afterward, so a regression cannot
   remove a meaningful file.

Model availability and instruction following can change. A retired endpoint or
a model that does not follow the exact tool-call instructions will fail these
tests even when the permission configuration is correct; inspect the failure
before changing the rules.
