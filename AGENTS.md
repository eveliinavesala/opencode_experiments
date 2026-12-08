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
   model only if it materially changed the committed content; message-only
   amendments add no attribution. Repeated amendments must not duplicate an
   existing model trailer.

6. Never guess or invent a provider or model identifier. If the hook cannot
   determine the model, leave the attribution absent and report the problem
   instead of adding a placeholder.

7. Preserve existing commit message content and trailers.

8. Never include `OPENCODE_SESSION_ID` or any other session identifier in
   commit messages, trailers, branches, or other attribution output. Only
   the provider and model identifiers belong in attribution.

9. After committing, verify the trailer with `git log -1 --format=full`.
   If attribution is missing or incorrect, report it rather than silently
   amending published history.
