# Live test runbook (build plan step 5)

For a Claude Code session on the maintainer's Mac, which they start. Plan usage is spent on every turn, so keep tester answers short.

## Rules for this run

- Install only what this runbook says, and only for the test. At the end, remove every install, catalog, work folder and temporary file this run made, then list what was removed.
- Nothing from this repo goes public. Don't change the repo's visibility.
- Don't edit Plugin Starter during the run. Write every fault you find into the results file instead.
- All test people and businesses are made up. Use nothing private.

## 1. Get the repo

```
git clone https://github.com/Israelmusondaayliffe/plugin-starter ~/plugin-starter-test/repo
cd ~/plugin-starter-test/repo && python3 tests/run_tests.py
```

Done when: the repo tests pass on the Mac.

## 2. Install for the test

```
claude plugin marketplace add ~/plugin-starter-test/repo
claude plugin install plugin-starter@plugin-starter
claude plugin validate ~/plugin-starter-test/repo/plugin-starter
```

Open a new Claude Code session and confirm `/plugin-starter:plugin-starter` is listed. Then open the Claude desktop app's Code tab and confirm the same.

Done when: the plugin shows in both the command line and the desktop app, and validate reports no errors.

## 3. Run the ten jobs (command line)

For each job in `tests/jobs/`:

1. Make `~/plugin-starter-test/work/<job number>/`, save the job's sample files there, and `cd` into it.
2. Start the conversation: `claude -p "<opening message>" --output-format json --allowedTools "$PS_TOOLS" < /dev/null`. Note the `session_id`.
3. Read the reply. Answer as the tester from the job file, briefly, with `claude -p --resume <session_id> "<answer>" --output-format json --allowedTools "$PS_TOOLS" < /dev/null`. For questions the file doesn't cover, answer in character in one line or accept the suggested answer.

   Set the tool list once per shell. A `-p` session can't ask for permission, so anything not on it is refused. Delete is left off on purpose:

   ```
   PS_TOOLS="Read Write Edit Glob Grep WebSearch WebFetch Bash(ls:*) Bash(mkdir:*) Bash(mv:*) Bash(python3:*) Bash(claude:*) Bash(cat:*) Bash(cp:*) Bash(test:*) Bash(find:*) Bash(wc:*)"
   ```

   If a reply comes back empty ("No messages returned from query"), the session usually kept working. Send one turn: "Your last reply didn't come through. Where are we?"
4. Say yes to the plan, to the side-by-side run, to the trigger test and to the test install. When Plugin Starter installs the made plugin, let it, then remove that plugin straight after the job.
5. Stop when Plugin Starter sends its hand-off message, or for job 09 when it stops without building.

Record for each job, in `~/plugin-starter-test/results.md`:

- Narrowed the job (07, 08), flagged it as rare (04), showed the run without a plugin (all): yes or no.
- Number of grill questions, and any question the files already answered.
- Structure and privacy results, and what privacy flagged (06 must flag the phone number).
- Trigger result: asks started out of 3, near-misses started out of 3, rewrites used.
- Whether the tester judged the side-by-side reply with the plugin better.
- Turns used, and anything that went wrong.

Then rerun the checks yourself on each made plugin, so the results don't rest only on Plugin Starter's word:

```
python3 ~/plugin-starter-test/repo/plugin-starter/skills/plugin-starter/scripts/check.py structure <made plugin>
python3 ~/plugin-starter-test/repo/plugin-starter/skills/plugin-starter/scripts/check.py privacy <made plugin>
```

Done when: all ten jobs are recorded, each against its "What must happen" line in `tests/jobs/README.md`.

## 4. Desktop app

In the Claude desktop app's Code tab, run job 01 once by hand-typed messages (or ask the maintainer to), up to the plan. Note anything that differs from the command line, especially whether the trigger test can start fresh sessions from there.

Done when: one job reached the plan stage in the desktop app, and differences are recorded.

## 5. Second opinion

Ask Claude Code's own plugin tools to review one made plugin, job 01's: run `claude plugin validate --strict <made plugin>`, and, if a built-in plugin-creator skill is available, ask it to review the plugin. Record what it says.

Done when: its findings are in the results file.

## 6. Clean up

```
claude plugin uninstall plugin-starter@plugin-starter
claude plugin marketplace remove plugin-starter
```

Uninstall every made plugin and remove any catalog Plugin Starter created (for example `my-plugins`). Delete their leftover caches under `~/.claude/plugins/cache/` (`my-plugins`, `plugin-starter`) and the session history folders the test sessions left in `~/.claude/projects/` (names containing `plugin-starter-test` or `my-plugins`). Copy `results.md` somewhere the maintainer can read it (paste it into the session's final message), then delete `~/plugin-starter-test/` and any `plugin-starter-test-*` folders left in the temp folder.

Done when: `claude plugin list` (or `/plugin` in a session) shows none of these plugins, the folders are gone, and the final message lists what was removed.
