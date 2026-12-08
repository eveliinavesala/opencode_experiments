# OpenCode commit attribution experiments

This repository documents and tests a workflow that records which AI model
wrote changes committed by OpenCode. The human Git author and committer remain
unchanged; each contributing model is recorded with a Git trailer:

```text
Co-authored-by: <provider>/<model-id> <opencode-agent[bot]@users.noreply.github.com>
```

## Design

The implementation has two parts:

- `setup/AGENTS.md` gives OpenCode persistent rules for truthful attribution.
- `setup/git-hooks/prepare-commit-msg` reads `OPENCODE_SESSION_ID`, queries the
  OpenCode session API, and appends the selected `provider/model` identifier.

The hook uses `jq` to read the API response and `git interpret-trailers` to
preserve commit formatting. It skips manual commits outside OpenCode, missing
model information, and exact duplicate trailers. Different models may use the
same `Co-authored-by` key and are recorded on separate lines.

See [setup/README.md](setup/README.md) for installation and design rationale.

## Attribution rules

The experiments established these rules:

1. Commit before switching models so the session's selected model matches the
   model that wrote the work.
2. Never guess or hard-code a model identifier.
3. Attribute only models that actually wrote changes through tools. Text that
   merely contains code or commands is not a completed code contribution.
4. Preserve existing trailers and avoid exact duplicates.
5. A content-changing amendment adds the current model while retaining earlier
   contributors. A message-only amendment adds nothing.
6. Session IDs remain internal and never appear in attribution output.

## Test execution and results

Each successful coding test ran in a separate test branch. The hook was allowed
to add attribution automatically; commits were inspected with
`git log -1 --format=full`. Those branches were merged into this documentation
branch before the existing artifacts were reorganized with `git mv`, retaining
their original commits and contents.

| Test | Execution | Result | Artifacts |
| --- | --- | --- | --- |
| Initial trailer format | Created a small file and verified the proposed trailer and human Git identity. | Format and blank-line separation verified. | `tests/01-manual-trailer/` |
| Live model lookup | Queried the current session through the OpenCode API before committing. | Returned the actual provider and model without a hard-coded name. | `tests/02-session-api/` |
| Automatic attribution | Created and committed a Markdown file without manually supplying a trailer. | The hook added the selected model automatically. | `tests/03-automatic-hook/` |
| Model switching | Changed models and made another ordinary commit. | The new commit recorded the newly selected model. | `tests/04-model-switch/` |
| Multiple models | Used five separate `opencode run --model ...` sessions to write JavaScript, Python, Bash, Ruby, and Go programs, one commit per model. | Every commit recorded the model that executed its tools. | `tests/05-multiple-models/` |
| Content and message-only amends | Model A wrote a file, model B changed it and amended, then model C amended without content changes. | A and B were retained exactly once; C was not added. | `tests/06-amendments/` |
| Local models without working tool execution | Asked installed Ollama models to create and commit a file. | They emitted text rather than performing the work, so no commits, attribution, or artifacts were created. | None |

### Duplicate-handling issue found during testing

The first implementation used `git interpret-trailers --if-exists doNothing`.
Testing showed that this suppressed a new model when any `Co-authored-by`
trailer already existed. The hook now checks for the complete trailer line and
adds the model only when that exact line is absent.

## GitHub squash merges

GitHub's default squash message concatenates commit subjects and bodies. This
can leave model trailers scattered between bullet points, with another trailer
at the end. Before merging, replace that generated text with a concise summary
and one contiguous trailer block at the very end:

```text
Add hello world examples

Add programs in JavaScript, Python, Bash, Ruby, and Go.

Co-authored-by: ollama-cloud/kimi-k3.1-pro <opencode-agent[bot]@users.noreply.github.com>
Co-authored-by: ollama-cloud/glm-5.3 <opencode-agent[bot]@users.noreply.github.com>
Co-authored-by: ollama-cloud/nemotron-3-super <opencode-agent[bot]@users.noreply.github.com>
Co-authored-by: ollama-cloud/glm-5.4 <opencode-agent[bot]@users.noreply.github.com>
Co-authored-by: ollama-cloud/deepseek-v4-pro <opencode-agent[bot]@users.noreply.github.com>
```

GitHub may visually group entries that share the same bot email, but the
individual model names remain in the commit message.

## Current limitations

- The session API reports the session's **selected** model. It does not provide
  complete per-request attribution for routing plugins or subagents that use a
  different model. Those cases still need separate testing.
- Setting a global `core.hooksPath` bypasses repository-local `.git/hooks`.
  Existing local hooks must be reviewed and integrated before adopting it.
- The hook requires the OpenCode CLI, a reachable OpenCode server, and `jq`.
- Failure to resolve the model must be reported rather than hidden with a
  placeholder trailer.
