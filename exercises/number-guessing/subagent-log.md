# Number-guessing subagent exercise

## Goal

Build a small Python terminal number-guessing game with focused tests. The main
Kimi K3.1 Pro agent coordinates the work; configured subagents handle bounded
exploration, research, implementation, review, and testing.

## Method

The main agent used OpenCode's `subagent` tool rather than shell-based
`opencode run` commands. Each section records the exact prompt, the returned
result, and the main agent's assessment. The tester's shell commands are also
recorded when available.

## Results

### Explore — `nemotron` assignment replaced by `gemma4:31b`

**Prompt**

> In /home/eve/Projects/RandomProjects/test, inspect the existing repository structure using only read-only tools. Recommend a location and file names for a small Python terminal number-guessing game, its focused tests, and a Markdown log documenting subagent prompts and output reviews. Do not edit anything. Return concise findings with relevant paths.

**Produced output**

Recommended `games/number-guessing/` with `game.py`, `test_game.py`, and
`subagent_log.md`.

**Main-agent review**

The recommendation was clear and respected the read-only constraint. I kept the
already-created `exercises/number-guessing/` location because this repository is
organized around learning exercises, and retained the existing hyphenated
Markdown filename. The useful part was the minimal game/test/log separation.

### General — `mimo-v2.6-flash`

**Prompt**

> Recommend 3–5 concise usability requirements for a small Python terminal number-guessing game used as a subagent coding exercise. Focus on clear prompts, input validation, feedback, and termination. Do not write code or edit files. If you use web sources, cite them; otherwise say that the recommendations are based on general design reasoning.

**Produced output**

Recommended self-describing prompts, recovery from invalid and out-of-range
input, too-high/too-low/correct feedback, clean win/quit/interrupt behavior, and
clear state transitions. It explicitly stated that these were general design
recommendations rather than web-researched facts.

**Main-agent review**

The output was relevant and honest about not using sources. For this small
exercise I will use clear prompts, invalid-input recovery, directional feedback,
attempt counting, and clean termination. Replay and attempt-limit scoring would
add unnecessary scope.

### Researcher — `deepseek-v4.1-flash:1017#low`

**Prompt**

> Compare two minimal testing strategies for a small Python terminal number-guessing game: (1) unit-testing a pure guess-feedback function and (2) driving the interactive program through subprocess input/output. Recommend a concise test plan that gives useful coverage without overengineering. Use primary sources if useful, distinguish facts from your recommendation, and do not edit files.

**Produced output**

Recommended combining pure-function unit tests with a small number of
subprocess smoke tests. It cited Python's `subprocess.run` documentation,
recommended deterministic target injection and a timeout, and advised substring
assertions instead of exact terminal output. It also warned against adding a
terminal-emulation dependency for this scope.

**Main-agent review**

The comparison was technically useful, especially deterministic targets and a
subprocess timeout. The response was much longer than requested for this small
exercise. I will use the standard-library `unittest` runner to avoid adding a
pytest dependency, with pure feedback tests and three small end-to-end cases.

### Coder — `glm-5.3-flash#low`

**Prompt**

> In /home/eve/Projects/RandomProjects/test, create exactly two files: exercises/number-guessing/number_guessing.py and exercises/number-guessing/test_number_guessing.py. Do not edit subagent-log.md or any other file, do not run Git operations, and do not run the tests because a separate tester will do that.
>
> Game requirements: Python 3 standard library only; default random integer target from 1–100; support an optional --target INTEGER argument for deterministic integration tests; expose a pure feedback(target, guess) function returning exactly 'Too low', 'Too high', or 'Correct'; clear interactive prompts; accept q to quit cleanly; recover from non-integer and out-of-range guesses without counting them as attempts; count valid in-range guesses; print a congratulatory message and attempt count on a correct guess.
>
> Test requirements: use unittest and standard library only; cover low/high/correct and boundaries for feedback; include three subprocess smoke tests for a winning sequence with both low and high feedback, recovery from non-numeric input followed by a win, and quitting. Use sys.executable, subprocess.run with text input, captured output, and a five-second timeout; assert useful substrings rather than exact full output. Keep the implementation and tests small and readable. Return a concise summary of what you wrote.

**Produced output**

Created only the requested game and test files. The implementation has a pure
feedback function, deterministic `--target`, input validation, quit handling,
and attempt counting. The tests use `unittest` and three subprocess smoke tests
with timeouts.

**Main-agent review**

The initial read shows that the output closely follows the specification and is
appropriately small. The coder respected file, Git, and test-execution limits.
The separate reviewer will look for correctness gaps before tests are run.

### Reviewer — `nemotron-3-super`

**Prompt**

> Review the newly created exercises/number-guessing/number_guessing.py and exercises/number-guessing/test_number_guessing.py in /home/eve/Projects/RandomProjects/test. Focus on correctness, input/termination edge cases, whether the tests support the requirements, and unnecessary complexity. You may read files and use git diff or git status only; do not edit files or run tests. Return actionable findings in severity order with file and line references. If there are no material findings, say so and stop.

**Produced output**

Found that subprocess tests depended on the caller's working directory, noted
missing end-to-end out-of-range coverage, and identified unhandled EOF and
keyboard interruption. It also confirmed that the current attempt-message
substring assertions were valid.

**Main-agent review**

The relative-path finding is material because the tester will run from the
repository root. Out-of-range coverage directly supports the input requirements.
EOF and interrupt handling are small usability improvements consistent with the
research recommendations. I will ask the same coder to correct these points;
the informational attempt-message note needs no change.

### Coder follow-up — `glm-5.3-flash#low`

**Prompt**

> Apply the review corrections to only exercises/number-guessing/number_guessing.py and exercises/number-guessing/test_number_guessing.py. Do not run tests or perform Git operations.
>
> 1. Make the subprocess script path independent of the caller's working directory by deriving it from __file__ (pathlib is allowed).
> 2. Add a subprocess test that enters 0, then 150, then 42; verify both out-of-range attempts are rejected and the win counts exactly one valid attempt.
> 3. Handle EOFError and KeyboardInterrupt around input so both print a clean goodbye message with the target and terminate without a traceback. Add a subprocess test for empty stdin/EOF. A simulated KeyboardInterrupt test is not needed.
> 4. Keep the existing attempt(s) message and avoid unrelated refactoring.
>
> Return a concise summary of the corrections.

**Produced output**

Made the subprocess path absolute from `__file__`, added out-of-range and EOF
coverage, and handled EOF and keyboard interruption cleanly. No unrelated files
or Git operations were touched.

**Main-agent review**

The follow-up directly addresses all selected review findings without widening
scope. The added coverage is still appropriate for the small exercise.

### Tester — `gpt-oss:20b#low`

**Prompt**

> In /home/eve/Projects/RandomProjects/test, run exactly this focused test command once: python3 -m unittest discover -s exercises/number-guessing -p test_number_guessing.py -v
>
> Do not edit files, run other commands, or retry without a new reason. Report the command, test count, pass/fail outcome, and any relevant failure details concisely. If permission or execution is blocked, report the blocker and stop.

**Command executed**

```sh
python3 -m unittest discover -s exercises/number-guessing -p test_number_guessing.py -v
```

**Produced output**

```text
Ran 10 tests in 0.317s
OK
```

**Main-agent review**

The tester ran only the requested command, reported the count and outcome
concisely, and did not retry or edit files. All ten unit and subprocess tests
passed, including path-independent execution from the repository root.

## Outcome

All six configured roles participated. The resulting game remains small and
uses only the Python standard library. Exploration informed placement, general
research informed usability, DeepSeek informed the test strategy, GLM wrote and
corrected the implementation, Nemotron reviewed it, and GPT-OSS ran the tests.
The log intentionally records both useful output and issues such as excessive
research detail rather than treating every subagent response as automatically
correct.

To play:

```sh
python3 exercises/number-guessing/number_guessing.py
```
