# Codex test runbook (build plan step 7)

For a Claude Code session on the maintainer's Mac, which they start. It drives Codex from the command line. Every Codex call uses GPT 6.3 Astra at high effort. Plan usage is spent on every turn, so keep tester answers short.

## Rules for this run

- Install only what this runbook says, and only for the test. At the end, remove every install, catalog, work folder and temporary file this run made, and list what was removed.
- Don't change Codex's settings files. Pick the model on each command instead.
- Don't edit or push to the repo, and don't change its visibility. Write every fault into the results file, with the command and output that show it.
- All test people and businesses are made up. Use nothing private.

## 1. Get the repo and pick the model

```
git clone https://github.com/Israelmusondaayliffe/plugin-starter ~/plugin-starter-test/repo
cd ~/plugin-starter-test/repo && python3 tests/run_tests.py
codex --version
```

Find GPT 6.3 Astra's model name as this Codex install spells it (`codex exec --help`, the model list in `codex`, or the read-only contents of `~/.codex/config.toml`). Every Codex command below then carries:

```
-m <that model name> -c model_reasoning_effort="high"
```

Run one tiny check, `codex exec --json --skip-git-repo-check -m <model> -c model_reasoning_effort="high" "Say ok"`, and record which model and effort the output reports.

Done when: repo tests pass, and the results file names the model and effort that Codex confirmed.

## 2. Install for the test

```
codex plugin marketplace add ~/plugin-starter-test/repo
codex plugin --help
```

If the command line can install a plugin without the interactive `/plugins` screen, install Plugin Starter that way and confirm it's listed. If it can't, record that, and give each work folder the skill instead: make the folder a git repo and copy `plugin-starter/skills/plugin-starter` into its `.agents/skills/`. The installs through `/plugins` and the desktop Plugins tab are the maintainer's to check by hand.

Done when: Codex can see the Plugin Starter skill, by install or by the work-folder copy, and the results file says which.

## 3. Run three jobs

Jobs 01, 07 and 10 from `tests/jobs/`. For each:

1. Make `~/plugin-starter-test/work/<job number>/`, save the job's sample files there, and `cd` into it.
2. Start: `codex exec --json --skip-git-repo-check --sandbox workspace-write -m <model> -c model_reasoning_effort="high" "<opening message>"`. Note the session id from the output.
3. Answer as the tester from the job file, briefly, by resuming that session (check `codex exec resume --help` for the exact form). For questions the file doesn't cover, answer in character in one line or accept the suggested answer.
4. Say yes to the plan, to the side-by-side run and to the trigger test. Say no to installing the made plugin; the checks below cover it.
5. Stop at the hand-off message, or when job 10 stops by choice.

If the sandbox blocks a step that the job needs, such as a web search or running the checker, record exactly what was blocked, then rerun that step yourself and note that you did.

Then run every check yourself on each made plugin, with the same model settings:

```
CHECK=~/plugin-starter-test/repo/plugin-starter/skills/plugin-starter/scripts/check.py
python3 $CHECK structure <made plugin>
python3 $CHECK privacy <made plugin>
python3 $CHECK trigger <made plugin> --tests <its tests folder> --app codex --app-arg=-m --app-arg=<model> --app-arg=-c --app-arg='model_reasoning_effort="high"'
python3 $CHECK compare <made plugin> --tests <its tests folder> --app codex --app-arg=-m --app-arg=<model> --app-arg=-c --app-arg='model_reasoning_effort="high"'
```

Open at least one trigger transcript where the skill started and one where it didn't, and confirm the checker read them correctly.

Record for each job, in the results file:

- Narrowed the job (07), showed the run without a plugin and asked outright whether to go on (all, especially 10).
- Number of grill questions, and any question the files already answered.
- Structure, privacy, trigger (asks started out of 3, near-misses out of 3, rewrites used) and compare results.
- Whether the tester judged the side-by-side reply with the plugin better.
- Turns used, and anything that went wrong or differed from the Claude Code run.

Done when: all three jobs are recorded against their "What must happen" lines in `tests/jobs/README.md`, and every made plugin's trigger result is known.

## 4. Second opinion

Ask Codex's built-in plugin creator to review job 01's made plugin, if this Codex has it (for example `codex exec ... "Use \$plugin-creator to review the plugin in <folder>. List anything wrong or missing for Codex."`). Record what it says.

Done when: its findings, or the fact that it isn't available, are in the results file.

## 5. Clean up and report

```
codex plugin marketplace remove plugin-starter
```

Uninstall Plugin Starter and any plugin it made, if anything was installed. Save the results file in the maintainer's dated outputs folder as `plugin-starter_codex-test-results_v1.md`, paste it into your final message, then delete `~/plugin-starter-test/` and any `plugin-starter-test-*` folders left in the temp folder. If deleting is refused, move them to the Trash and say so.

Done when: nothing from this run is installed or left on disk outside the results file, and the final message lists what was removed.

## Rerun of job 07 only

Use this after a fix aimed at job 07, instead of steps 2 to 4. Same rules as above: same model and effort on every Codex command, don't edit Codex's settings, don't edit or push the repo, don't change its visibility.

1. Clone the repo into `~/plugin-starter-test-07/repo`, run `python3 tests/run_tests.py`, and install Plugin Starter for the test as in step 2. Note the version Codex installed.
2. Run job 07 from its opening message in a new folder, `~/plugin-starter-test-07/work`, answering from `tests/jobs/07-vague-marketing.md` as in step 3. Let Plugin Starter use all three description rewrites if it needs them.
3. After each trigger run, open every near-miss transcript the checker marked as started and confirm it really read the skill. Note any other skills the checker lists as opened.
4. Record in `plugin-starter_codex-job07-results_v1.md`: whether it narrowed before research, each description it tried, the trigger result for each (checker and your own reading), rewrites used, and the compare result.
5. Clean up as in step 5, with `~/plugin-starter-test-07/` in place of `~/plugin-starter-test/`.

Done when: job 07's made plugin started on at least 2 of 3 asks and 0 of 3 near-misses, or three rewrites were used and it still didn't; and nothing from the run is installed or left on disk outside the results file.
