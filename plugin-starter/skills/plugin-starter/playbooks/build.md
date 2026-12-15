# Stage 5: Build

Make the plugin from the approved plan, check it, test it in fresh sessions, install it with the person's okay, and hand it over. Read [../references/good-skill.md](../references/good-skill.md) and [../references/packaging.md](../references/packaging.md) before step 1.

`CHECK` below means `python3 <this skill folder>/scripts/check.py`.

## Steps

### 1. Write the skill

Write the plugin into `<work folder>/<plugin-name>/`, following the plan and the good-skill reference.

- Write `SKILL.md`: the description first, then the job, the steps with a "Done when" line each, the checks before finishing, what it never does, and what it does when something is missing.
- Keep the main file under about 150 lines. Move long detail, such as a full style guide or a long checklist, into a reference file that the main file points to, and say when to open it.
- Put the cleaned examples in an `examples/` folder inside the skill, and point to them from the steps that need them.
- Use no app names in the skill. Where a step works differently in Claude Code and Codex, add a short note saying how.
- Add a script only if the plan has one.
- Every file in the skill must be pointed to by a step. If you move an example into the main file, remove the old file.

Done when: every step in the plan appears in the skill, every line of the skill comes from the plan, and every file in it is used.

### 2. Make the setup files

Make the setup files for both apps, exactly as [../references/packaging.md](../references/packaging.md) shows, with the author's name they gave. Start the version at 0.1.0. Add a README and a licence only if they're publishing or sharing.

Done when: both setup files exist and name the plugin the same way.

### 3. Run the structure check

Run `CHECK structure <plugin folder>`. Add `--published` if they're publishing.

Fix every error and rerun until it passes. Warnings need a reason to stay; tell the person any you keep.

Done when: the structure check passes.

### 4. Run the privacy check

Run `CHECK privacy <plugin folder>`. If they named people, clients or companies during the grill, put those names in a text file, one per line, and add `--names <file>`. Keep that file in `tests/`, never in the plugin.

Show the person each flag in plain words: what was found and where. For each one, they either remove it or say it's fine to keep. Write the flags they keep into `tests/cleared.txt`, one id per line, as the check prints them. Then rerun with `--cleared tests/cleared.txt` until no uncleared flags are left.

Done when: the privacy check reports nothing left to clear.

### 5. Make the test kit

Write `tests/asks.json` from the grill:

```json
{
  "skill": "<skill name>",
  "real_request": "<the request from the audit>",
  "inputs": ["<copy of a file the request works from>"],
  "should_start": ["<ask 1>", "<ask 2>", "<ask 3, with none of the job's usual words>"],
  "should_not_start": ["<near-miss 1>", "<near-miss 2>", "<near-miss 3>"]
}
```

Copy the files the request works from into `tests/` and list them under `inputs`, by name. Each test session gets its own copy, so the real files are never touched. Leave `inputs` out if the request needs no files. The real request must hold every fact the plugin needs to finish, so the test shows a result and not a question.

Copy the asks and near-misses from `notes.md` word for word. If any are missing there, ask the person for them now rather than writing your own.

Done when: `tests/asks.json` has one complete real request with its input files, three asks and three near-misses, all from the grill.

### 6. Run the side-by-side test

Tell them this starts two fresh sessions, which uses their plan, and get their okay. Then run `CHECK compare <plugin folder> --tests <tests folder> --app <claude or codex>`.

Show them both results, the one with the plugin and the one without, and ask which is better and what's still missing. Their judgment decides. If the plugin's result isn't better, go back to the grill for what's missing, then rebuild.

If a session couldn't open a file or run a step, read its saved transcript. A tool the session wasn't allowed to use is a fault in the test, not in the plugin: tell the person, and don't change the plugin to get round it.

Done when: they said the plugin's result is better.

### 7. Run the trigger test

Tell them this starts six fresh sessions, which uses their plan, and get their okay. Then run `CHECK trigger <plugin folder> --tests <tests folder> --app <claude or codex>`.

It passes when the plugin started on at least 2 of the 3 asks and on none of the 3 near-misses. Code counts this from the sessions, not you. Tell them the counts in plain words, such as "it started on 3 of your 3 asks and on none of the 3 near-misses".

If a session shows COULD NOT RUN, there is no result yet: nothing started. Follow the checker's note, which usually means running the same command where new sessions can start, and don't change the plugin for it.

The sessions are walled off from the person's own setup: no memory, connectors, web, other skills or files outside the session's folder. Only this plugin is there, so the count is about it alone.

If it fails, first read the transcript of each near-miss that started it, to see what pulled it in. In Codex the session may have seen only the skill's name: if a near-miss on the same subject opened it, rename the skill for the place and form of its result, as the good-skill reference says. Otherwise rewrite only the description. Show them the change, and run it again. Do this up to three times. If it still fails, tell them plainly that it may not start on its own every time, and show them how to start it by name. Don't keep rewriting.

Done when: the trigger test passed, or three rewrites were tried and they know how to start it by name.

### 8. Rerun the checks

Rerun the structure and privacy checks, because the description or files may have changed. If the skill changed in any way after the trigger test, run the trigger test again too, with their okay, so its result describes the plugin they'll install.

Done when: both checks pass on the final plugin, and the last trigger test ran on that same plugin.

### 9. Install it, with their okay

Ask whether to install it in the app they use now, and say what that changes on their computer. Install only after their yes, as [../references/packaging.md](../references/packaging.md) shows. Then start a new session and check that the plugin is there.

Remove any test copies and temporary files you made. The test kit and results stay in `tests/`, outside the plugin. If something couldn't be removed, say exactly what is left and where.

Done when: they confirmed the plugin shows in a new session, and no test copies are left, or they know what is.

### 10. Hand it over

Send a short hand-off message:

- What the plugin does, in one sentence.
- How to start it by name: in Claude Code, type `/<plugin-name>:<skill-name>`. In Codex, type `$<skill-name>` in the command line, or `@` and its name in the desktop app.
- One line: "Use it on your next three real jobs, then come back to me with what went wrong and I'll fix it."
- If the grill already settled publishing, don't ask again: say it's set up for their own use and they can ask later. Otherwise ask whether they want to publish or share it. If they do, help them: add a README with install steps for both apps (plus team notes if it's for work), ask which licence they want (suggest MIT, which lets anyone use it with credit), and walk them through it. Making it public is their step, done only after their yes.

Done when: the hand-off message is sent.

## Coming back to fix it

When they come back with what went wrong:

1. Read `notes.md`, `plan.md` and the plugin.
2. Grill only on what went wrong, one question at a time.
3. Change the plugin and raise the version's last number, from 0.1.0 to 0.1.1 and so on.
4. Rerun steps 3 to 8, then reinstall with their okay.

Moving to 1.0.0 is their call, once it has held up on real jobs.
