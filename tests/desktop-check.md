# Desktop app check, by computer use

For a Claude Code session on the maintainer's Mac. Each desktop app is checked by the other agent using computer use: you (Claude Code) check the Codex desktop app, and Codex checks the Claude desktop app's Code tab. Do part A, then part B, never both at once, because both drive the same screen.

Rules for the whole run:
- Use the repo clone at `~/plugin-starter-test-desktop/repo` (clone it from `Israelmusondaayliffe/plugin-starter`, main). Don't edit or push the repo or change its visibility.
- Every Codex command carries `-m gpt-6.3-astra -c model_reasoning_effort="high"`. Don't edit Codex's or Claude's settings files by hand.
- Install only Plugin Starter, only for this check, and remove it after.
- Type only the messages written here. Answer Plugin Starter's questions with the job 01 answers in `tests/jobs/01-weekly-client-update.md`.
- If computer use isn't available to an agent, or an app or permission is missing, stop that part and record the exact missing step. Don't work round it.

## Before you start

Check that you have a computer-use tool. If not, record "Claude Code has no computer use in this session" and skip to part B.

```
git clone https://github.com/Israelmusondaayliffe/plugin-starter ~/plugin-starter-test-desktop/repo
cd ~/plugin-starter-test-desktop/repo && python3 tests/run_tests.py
```

## A. You check the Codex desktop app

1. Add the catalog: `codex plugin marketplace add ~/plugin-starter-test-desktop/repo`.
2. With computer use, open the Codex desktop app, open the Plugins tab, find Plugin Starter and install it. Screenshot the installed entry and the version it shows.
3. Start a new chat. Type `@` and confirm Plugin Starter is listed. Then send: "I write the same Friday update to my three clients every week. Can you turn that into a plugin?"
4. Watch the reply. Record whether Plugin Starter started, whether it asked one question at a time with its recommended answer, and whether it asked where to keep the work folder. Answer three questions from the job 01 file, then stop.
5. Uninstall Plugin Starter from the Plugins tab, then run `codex plugin marketplace remove plugin-starter`. Confirm `codex plugin list` no longer shows it.

Done when: steps 2 to 4 are recorded with screenshots, and nothing is left installed.

## B. Codex checks the Claude desktop app

1. Check whether Codex can use computer use from here: run one `codex exec --json --skip-git-repo-check -m gpt-6.3-astra -c model_reasoning_effort="high" "List the tools you can use in this session, and say whether any of them can see and control this Mac's screen."` and read its answer and the session's tool list. If it can't, record exactly what it says is missing and stop part B.
2. Add the catalog for Claude Code: `claude plugin marketplace add ~/plugin-starter-test-desktop/repo`.
3. Start Codex with this request, and let it work:

   > Use computer use on this Mac. Open the Claude desktop app, go to the Code tab and start a new session in the folder ~/plugin-starter-test-desktop/work (make it if needed). Type /plugin, install plugin-starter from the plugin-starter marketplace, then start a new session. Type /plugin-starter: and take a screenshot showing whether the skill is listed. Then send: "I write the same Friday update to my three clients every week. Can you turn that into a plugin?" Answer its first three questions with the answers in ~/plugin-starter-test-desktop/repo/tests/jobs/01-weekly-client-update.md, then stop. Report whether Plugin Starter started, whether it asked one question at a time with a recommended answer, and whether it asked where to keep the work folder. Don't change any settings, and don't install anything else.

4. Read Codex's report and its screenshots, and check them against the screen yourself.
5. Remove it: `claude plugin uninstall plugin-starter@plugin-starter` and `claude plugin marketplace remove plugin-starter`. Confirm `claude plugin list` no longer shows it.

Done when: Codex's run is recorded with screenshots, or the missing step is recorded, and nothing is left installed.

## Clean up and report

Delete `~/plugin-starter-test-desktop/` (move it to the Trash if deleting is refused) and any Codex session files this run left in `~/.codex/sessions/` for today. Save `plugin-starter_desktop-check-results_v1.md` in the maintainer's dated outputs folder, with each part's result, screenshots' locations and what was removed, and paste it into your final message.
