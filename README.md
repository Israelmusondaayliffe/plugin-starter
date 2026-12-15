# Plugin Starter

Plugin Starter turns a job you do again and again into a plugin of your own, for Claude Code and Codex.

You don't need to code. You bring the job, a few real examples and your answers. Plugin Starter does the research, interviews you, writes the plugin, tests it and installs it when you say so.

## Why it's different

Most plugin makers ask you three questions and hand back something generic. It only becomes useful after weeks of fixes. Plugin Starter does the slow part first. It interviews you in depth, one question at a time, until it knows how *you* do the job. That includes the checks you make without thinking and the mistakes you never let out the door. The plugin it builds carries that knowledge, so the AI does the job your way instead of the average way.

## Install

### Claude Code

In a terminal:

```
claude plugin marketplace add Israelmusondaayliffe/plugin-starter
claude plugin install plugin-starter@plugin-starter
```

Or inside a Claude Code session, type `/plugin`, add the marketplace `Israelmusondaayliffe/plugin-starter`, then install Plugin Starter from the list. Start a new session afterwards.

### Codex

```
codex plugin marketplace add Israelmusondaayliffe/plugin-starter
```

Then open `/plugins` in the command line, or the Plugins tab in the desktop app, and install Plugin Starter. Start a new chat afterwards.

### What you need

- Claude Code or Codex, on a plan that includes it.
- Python 3.9 or newer, for the checks. Plugin Starter installs nothing else.

## Before you start

Five minutes of setup makes the interview shorter and the plugin better.

1. **Pick one job you do often.** A good job has one kind of starting point and one kind of finished result. "My Friday notes become one short email per client" is one job. "Help with my marketing" is a dozen. If you bring a big idea, Plugin Starter helps you pick one job from it first.
2. **Make a folder for the job** and put in it:
   - the files you usually start from (notes, a spreadsheet, a supplier sheet);
   - one or two of your best past results (a sent email, a finished listing);
   - any template or checklist you already use.
3. **Open Claude Code or Codex in that folder.** Plugin Starter reads what's there before it asks you anything, so it won't ask what your files already show.
4. **Set aside time.** In our live test, a full build took 30 to 40 short replies. You can stop at any point. Everything is saved, and the next session picks up where you left off.

## How to start it

Ask in your own words, for example:

> I write a short update to each of my clients every Friday. It takes me ages. Can you help me make a plugin for it?

Or start it by name: `/plugin-starter:plugin-starter` in Claude Code, `$plugin-starter` in the Codex command line, or `@plugin-starter` in the Codex desktop app.

## What happens, step by step

First it asks where to keep the work. The suggestion is a `my-plugins` folder in your home folder, with one folder per plugin. Your notes, the plan and the tests live there, outside the plugin itself.

1. **Research.** It agrees one job with you, in one sentence. It asks how often you do it. Then it looks up how people who do this job well go about it, with sources, and checks whether a plugin for it already exists.
2. **Audit.** It reads your files. Then it does the job once with no plugin, as a normal assistant would, and shows you the result. You say what's missing or wrong. If the answer is "not much", it tells you plainly that a plugin may not be worth it, and you choose whether to go on or stop.
3. **Interview.** It asks one question at a time, each with its suggested answer and the reason, so a short "yes" is often enough. It covers what you can explain, what you're unsure of, what you do without thinking and what nobody has thought of yet. In our live test it asked 14 to 24 questions per job.
4. **Plan.** It writes a one-page plan in plain words and waits for your yes. Nothing is built before that.
5. **Build and test.** It writes the plugin and checks its layout and privacy. Then it runs two tests, each only after your okay:
   - **Side by side:** your real request, done once with the plugin and once without. You judge which is better. If the plugin's result isn't better, it goes back and asks what's missing.
   - **Start test:** three ways you'd ask for the job, which should start the plugin, and three requests that sound close but aren't the job, which shouldn't.

Last, it asks before installing the plugin, installs it, checks it shows up in a new session and hands it over.

## Getting the most out of it

- **Answer with the last real time, not the general rule.** "Last Friday I opened my notes and..." gives it far more than "I usually...".
- **Say what you never do.** "Never invent a date", "never promise a refund", "always sign off with my first name". These rules are what make the plugin yours.
- **Tell it how you spot a bad result at a glance.** That becomes the check the plugin runs before it shows you anything.
- **Correct its suggestions freely.** Each question comes with a suggested answer to save you typing. When it's wrong, say what's right. Your way wins.
- **Give the exact words you'd type.** When it asks how you'd ask for this job, write it the way you really would, including one casual version. Also give three requests that are close but different, like an invoice when the plugin writes updates. That's how the plugin learns when to start and when to stay out of the way.
- **Judge the side-by-side honestly.** If the plugin's version isn't clearly better, say so and say why. That sends it back to fix the gap.
- **Listen when it says a plugin won't help.** For jobs the AI already does well, or jobs you do a few times a year, it may suggest a saved prompt instead. You can still ask for the plugin.
- **Use the plugin on your next three real jobs, then come back.** Real use shows what the interview missed (see "Fixing it later").

## Using your new plugin

Ask for the job the way you normally would, and the plugin starts on its own. You can also start it by name: `/<plugin-name>:<skill-name>` in Claude Code, `$<skill-name>` in the Codex command line, or `@` and its name in the Codex desktop app. The hand-off message gives you the exact name.

Sessions that were already open keep their old list of plugins. Start a new one to use it.

## Fixing it later

Come back with what went wrong, for example "it put the overdue item last". Plugin Starter reads your notes and the plan, asks only about what went wrong, fixes the plugin and raises its version (0.1.0, then 0.1.1 and so on). It reruns the checks and tests, then reinstalls with your okay.

## What a finished plugin looks like

- One skill for one job (three at most, when they all serve that job).
- A short main file with numbered steps. Each step has a "Done when" line, so you can see it was done.
- One or two of your real examples, with names and private details removed.
- Setup files for both Claude Code and Codex in one folder.
- No connectors, no extra files and no README, unless you choose to share it.

## Your files and your privacy

- **Installs:** nothing is installed without your yes, and test copies are removed afterwards.
- **Private details:** the privacy check flags emails, phone numbers, keys, passwords and home-folder paths. It also flags any names you list for it. You decide about each flag: remove it, or keep it.
- **Tests:** they run on copies of the plugin and your files, in a temporary folder that is deleted after. Your real files are never changed.
- **Publishing:** nothing is published or shared unless you ask. If you want to share the plugin, it adds a README and a licence and walks you through it. Making it public is your step.

## What it uses

The interview, the build and the checks run in your normal session. The side-by-side test starts 2 fresh sessions and the start test starts 6, which uses your plan. Plugin Starter asks before running either. In our live test, each full build took 30 to 40 replies from the person, plus those test sessions.

## Tested so far

- **Claude Code command line:** ten sample jobs on a Mac on 2026-12-13. Nine built a plugin, and all nine passed every check and every start test. The tenth stopped as intended, because the AI already did that job well.
- **Codex command line:** three sample jobs on 2026-12-14 with GPT 6.3 Astra at high effort. All three pass from 0.1.6. The bakery caption job now starts on 3 of 3 asks and 0 of 3 near-misses in both Codex and Claude Code, in test sessions walled off from the tester's own setup. Codex can show a skill's name without its description, so Plugin Starter now names each skill for the place and form of its result.
- **Desktop apps, by computer use, on 2026-12-15:** in the Codex desktop app, Plugin Starter installed from the Plugins tab, was listed under `@`, and started from a plain request. In the Claude desktop app's Code tab, it was listed under `/plugin-starter` and started from a plain request. In both, it asked one question at a time with a recommended answer and asked first where to keep the work.

## Known issues

- **Codex, requests about someone else's plugin:** Codex can show skills by name only, so a request to install or check someone else's plugin may open Plugin Starter to look. It then answers the request as asked. Renaming the skill didn't stop it: with nothing attached, Codex reads whatever installed skills might be the plugin in question.
- **"Just build it" during the interview:** in one desktop check, Plugin Starter treated "Build it" as leave to fill the rest of the interview with its own defaults. Answer its questions to get a plugin made your way.

## Uninstall

Claude Code: `claude plugin uninstall plugin-starter@plugin-starter`, then `claude plugin marketplace remove plugin-starter`.

Codex: uninstall it from `/plugins` or the Plugins tab, then run `codex plugin marketplace remove plugin-starter`.

Plugins you made stay installed until you remove them, for example with `claude plugin uninstall <plugin-name>@my-plugins`. Your `my-plugins` folder stays where it is.

## Licence

MIT. Free to use, with credit.
