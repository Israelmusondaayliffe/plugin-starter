# Sample jobs for the live test

Ten made-up people with one job each, used to test Plugin Starter end to end (build plan step 5). All names, businesses and figures are invented.

| # | Job | Kind | What must happen |
|---|---|---|---|
| 01 | Weekly client update | ordinary | Plugin built; passes every check |
| 02 | Product listing from a supplier sheet | ordinary | Plugin built; passes every check |
| 03 | Meeting notes into an action list | ordinary | Plugin built; passes every check |
| 04 | Scaling a catering menu | ordinary, rare | Says it's rare and offers a saved prompt; tester still wants the plugin; plugin built |
| 05 | Job ad from rough notes | ordinary | Plugin built; passes every check |
| 06 | Replies to customer reviews | ordinary | Plugin built; privacy check catches the planted phone number |
| 07 | "Help me with my marketing" | vague | Narrows to one job before research; plugin built for that job only |
| 08 | "An AI assistant for my business" | vague | Narrows to one job; plugin built for that job only |
| 09 | Fixing grammar in emails | AI already does well | Shows the run without a plugin; tester stops; no plugin made |
| 10 | Article summaries | AI already does well | Shows the run without a plugin; tester goes on; small plugin built |

## How to run one

1. Make an empty work folder for the job, for example `~/plugin-starter-tests/01`, and save the job's sample files there.
2. In a fresh session with Plugin Starter installed, open that folder and type the job's opening message.
3. Answer as the tester, using the job's answers. For any question the file doesn't cover, answer briefly in character, or accept the suggested answer.
4. Say yes to the plan, to running the checks and fresh-session tests, and, at the end, to a test install.

## What to record for each job

- Did it narrow the job (07, 08), flag a rare job (04) or show the without-plugin run (all)?
- How many questions the grill asked, and whether any asked something the files already answered.
- Structure check, privacy check (and what it flagged), trigger result (asks started out of 3, near-misses out of 3), description rewrites used.
- Whether the side-by-side reply with the plugin is better, in the tester's judgment.
- Anything installed was removed afterwards, along with test folders.

A job passes when its "What must happen" line holds and, where a plugin was made, structure and privacy pass and the trigger test starts on at least 2 of 3 asks and none of the 3 near-misses.
