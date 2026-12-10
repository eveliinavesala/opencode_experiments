# Cost-aware OpenCode subagents

The active configuration is the global `~/.config/opencode/opencode.json`.
This directory's `opencode.json` is a documentation and backup copy; it is not
loaded as project configuration. The settings keep **Kimi K3.1 Pro** as the
main model and assign cheaper Ollama Cloud models to focused subagent roles. Prices below are
USD per million tokens, checked on 2026-12-10 from the OpenCode model catalog
and Ollama pricing page. Pricing and availability can change.

## Selected roles

| Agent | Model | Best used for | Input | Cached input | Output | Context | Step limit |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Main `build` | `kimi-k3.1-pro` | Orchestration, complex implementation, final decisions | $2.00 | $0.20 | $10.00 | 1M | — |
| `plan` | `inkling-2-small#medium` | Read-only repository analysis and implementation planning | $0.30 | $0.03 | $1.00 | 1M | 12 |
| `explore` | `gemma4:31b` | Efficient codebase search, file finding, concise summaries | $0.14 | $0.05 | $0.40 | 256K | 6 |
| `general` | `mimo-v2.6-flash` | Documentation research, general agents, visual context | $0.14 | $0.0028 | $0.28 | 1M | 8 |
| `researcher` | `deepseek-v4.1-flash:1017#low` | Technical research, comparisons, and source-backed findings | $0.15 | $0.003 | $0.60 | 1M | 12 |
| `architect` | `muse-spark-open#medium` | System design, complex trade-offs, implementation architecture | $1.25 | $0.15 | $4.25 | 1M | 12 |
| `reviewer` | `nemotron-3-super` | Reasoning-heavy but read-only code review | $0.015 | $0.015 | $0.60 | 256K | 6 |
| `tester` | `gpt-oss:20b#low` | Low-latency test execution and failure reporting | $0.07 | $0.035 | $0.30 | 128K | 8 |
| `coder` | `glm-5.3-flash#low` | Small, focused agentic coding changes | $0.15 | $0.03 | $0.50 | 1M | 10 |

All selected models advertise tool support in the current OpenCode catalog.
Nemotron Super is text-only. Gemma, MiMo Flash, and GLM Flash support visual
input; the `tester` uses GPT-OSS with low reasoning effort.

## Why these models

- **Inkling 2 Small** is designed for agentic coding, research, and knowledge
  work, with tool support, visual input, variable reasoning, and a 1M context.
  As the primary `plan` agent, its medium variant and 12-step limit provide
  bounded planning at substantially lower cost than Kimi. Published benchmark
  claims are vendor-reported; real planning tasks should determine whether it
  remains the default.
- **Gemma 4 31B** provides tool-capable exploration at low cost. It replaces
  Nemotron Nano because the integration test found that Ollama had retired the
  Nano endpoint even though it still appeared in the model catalog.
- **MiMo Flash** is trained for coding, general agents, and visual tasks, with
  particularly low output and cached-input prices.
- **DeepSeek V4.1 Flash 1017** provides a dedicated research-assistant role
  with a 1M context, tool and visual-input support, and configurable reasoning.
  The `low` variant and twelve-step limit keep investigations bounded while
  leaving room to summarize gathered sources.
- **Muse Spark Open** targets long-horizon tasks, complex software engineering,
  and multi-step reasoning. As `architect`, it handles difficult design work
  rather than inexpensive routine exploration. Its higher output price and Muse
  Model License conditions make deliberate, bounded use important.
- **Nemotron Super** targets reasoning, collaborative agents, and high-volume
  workloads. It is reserved for review because its output costs more than Nano.
- **GPT-OSS 20B** is designed for lower-latency and specialized use cases, with
  configurable reasoning effort suitable for focused test runs.
- **GLM Flash** is designed for sustained agentic coding and visual coding at a
  much lower price than the main Kimi model. The `low` variant limits
  unnecessary reasoning effort.

## Loop safeguards

OpenCode's `steps` setting is a hard per-run limit. On the final step it removes
tools and asks the subagent to summarize, preventing an unbounded tool loop.
The limits above are starting points for experimentation, not proof of quality.

Each agent also has:

- An explicit stop condition and instructions not to repeat unchanged work.
- Permission to report a blocker and stop instead of retrying indefinitely.
- No permission to launch nested subagents.
- Shared top-level rules deny force-push commands, file/directory removal
  through `rm`, and permission changes through `chmod` for every agent,
  including the main `build` agent.
- Read-only roles start with all actions denied, then allow only the tools they
  need. This also limits writes through non-shell tools and MCP servers.
- Broad file-read permission is followed by explicit denial of `.env` and
  `.env.*` files, with `.env.example` allowed. This preserves the intended
  ordering over OpenCode's default environment-file prompts. Other tools such
  as `grep` can still expose matching lines, so real secrets should be kept out
  of the project where possible.
- Exploration and research roles cannot use the shell. The reviewer can run only
  `git diff` and `git status` in addition to its read-only discovery tools.
- Tester shell commands require approval; destructive or force-push commands
  remain explicitly denied after the broad approval rule.
- The coder cannot perform Git branch, commit, or push operations.

OpenCode matches shell permissions against raw command text. These rules are
workflow guardrails, not a security boundary; commands such as `find . -delete`
illustrate why a policy-enforced sandbox such as OpenShell is needed for
stronger isolation.

The parent remains responsible for choosing the correct role, reviewing output,
and making Git commits. A step limit contains cost and looping but cannot
guarantee correctness.

## Sources

- [Ollama pricing](https://ollama.com/pricing)
- [Gemma 4](https://ollama.com/library/gemma4)
- [Nemotron Super](https://ollama.com/library/nemotron-3-super)
- [MiMo Flash](https://ollama.com/library/mimo-v2.6-flash)
- [DeepSeek V4.1 Flash](https://ollama.com/library/deepseek-v4.1-flash)
- [GPT-OSS](https://ollama.com/library/gpt-oss)
- [GLM Flash](https://ollama.com/library/glm-5.3-flash)
- [Muse Spark Open](https://ollama.com/library/muse-spark-open)
- [Inkling 2 Small](https://ollama.com/library/inkling-2-small)
- [Inkling model card](https://thinkingmachines.ai/model-card/inkling-2-small/)
- [OpenCode agents and step limits](https://opencode.ai/docs/agents)
