## Priority: dedicated Git branches

When using Git, always create a dedicated branch for each feature or coherent
task. Do not commit directly to `main`. Use a short, lowercase,
hyphen-separated description with a common category prefix, for example:

- `feat/add-commit-attribution`
- `fix/duplicate-attribution-trailers`
- `docs/attribution-guide`
- `test/model-switch-attribution`
- `chore/update-git-hooks`

## Git commit attribution

When creating Git commits:

1. Preserve the configured human Git author and committer.

2. Commit before changing the OpenCode session's model. This ensures that
   the model recorded for the commit is the model that materially
   contributed to the changes. If another model is needed for later work,
   commit the current work first.

3. A global `prepare-commit-msg` hook automatically adds this trailer using
   the selected model reported by the current OpenCode session:

   Co-authored-by: <provider>/<model-id> <opencode-agent[bot]@users.noreply.github.com>

   Create commits normally; do not manually add this trailer. The hook reads
   `OPENCODE_SESSION_ID`, queries the session API, and skips duplicate
   trailers. Manual commits outside OpenCode are not attributed.

4. Attribute only models that actually wrote the committed changes through
   tools. If a model merely prints code or instructions without executing
   tools, do not save that output, commit on its behalf, or attribute the
   commit to it. Record the attempt as unsuccessful instead.

5. When amending a commit, preserve its existing attribution. Add the current
   model only if it materially changed the committed file contents. Editing
   only the Git commit message, including through `git commit -m` or
   `git commit --amend`, adds no attribution. Comments, documentation, and
   other natural-language text added to a committed file count as content
   contributions. Repeated amendments must not duplicate an existing model
   trailer.

6. Never guess or invent a provider or model identifier. If the hook cannot
   determine the model, leave the attribution absent and report the problem
   instead of adding a placeholder.

7. Preserve existing commit message content and trailers.

8. Never include `OPENCODE_SESSION_ID` or any other session identifier in
   commit messages, trailers, branches, or other attribution output. Only
   the provider and model identifiers belong in attribution.

9. Do not silently amend published history. Always report to the user what was amended why.

## Subagent delegation

When running as the main `build` agent, act primarily as a coordinator and
delegate matching work to subagents by default:

- Use `explore` for codebase discovery, file finding, and concise read-only
  analysis.
- Use `general` for documentation lookups, web research, and straightforward
  general-purpose tasks.
- Use `researcher` for deeper technical research, comparisons, and
  source-backed findings.
- Use `coder` for small, well-scoped implementation changes.
- Use `tester` to run focused tests and report failures.
- Use `reviewer` to review non-trivial changes for correctness, regressions,
  security, and missing tests before finalizing them.

Launch independent subagents in parallel. Give each one a specific scope and
the context it needs, avoid assigning overlapping work, and continue with
non-overlapping coordination while they run. Review and integrate their output
rather than repeating the same work yourself.

Handle a task directly only when no subagent fits, the task is trivial, or
delegation would add more overhead than value. The main agent remains
responsible for final decisions, integration, and Git commits.
