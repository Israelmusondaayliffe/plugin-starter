# Plugin Starter

Turn a job you do again and again into a plugin of your own, for Claude Code and Codex.

Most plugin makers ask a few questions and hand back something generic that only becomes useful after weeks of fixes. Plugin Starter does the slow part first:

1. **Research:** narrows the idea to one job and looks up how that job is done well, with sources.
2. **Audit:** reads your files and examples, and runs the job once without a plugin so there is something to compare against.
3. **Grill:** interviews you in depth, one question at a time, each with its suggested answer, until what you know, what you assume and what you haven't thought of are all on the table.
4. **Plan:** writes a short plan and waits for your yes.
5. **Build:** writes a lean plugin, checks its layout and privacy, tests that it starts when it should and stays quiet when it shouldn't, and installs it only when you say so.

Everything is saved in a work folder as it goes, so you can stop and pick up later.

## Install

### Claude Code

```
/plugin marketplace add Israelmusondaayliffe/plugin-starter
/plugin install plugin-starter@plugin-starter
```

Start it by asking for help turning a job into a plugin, or by name: `/plugin-starter:plugin-starter`.

### Codex

```
codex plugin marketplace add Israelmusondaayliffe/plugin-starter
```

Then open `/plugins` in the CLI, or the Plugins tab in the desktop app, and install Plugin Starter. Start it by asking, or by name: `$plugin-starter` in the CLI, `@plugin-starter` in the desktop app.

## What you need

- Claude Code or Codex, on a plan that includes it.
- Python 3.9 or newer for the checks. Nothing else is installed.

The trigger test and the side-by-side comparison start fresh sessions, which uses your plan. Plugin Starter asks before running either. Each session works in its own temporary folder, on copies of the plugin and of your files, so your real files are never changed.

## What a made plugin looks like

One skill (three at most), a short main file with numbered steps that each say when they're done, reference files read only when needed, setup files for both apps at version 0.1.0, and nothing else. Notes, plans and tests stay in the work folder, outside the plugin. No README unless you publish it.

## Limits

- Made plugins use a layout that Claude chat and ChatGPT uploads are expected to accept; that hasn't been tested yet.
- The Codex trigger test reads which skill files a session opened. It is checked against sample transcripts, not yet against a live run.

## Uninstall

Claude Code: `/plugin uninstall plugin-starter@plugin-starter`, then `/plugin marketplace remove plugin-starter`.
Codex: uninstall from `/plugins` or the Plugins tab, then `codex plugin marketplace remove plugin-starter`.

## Licence

MIT. Free to use.
