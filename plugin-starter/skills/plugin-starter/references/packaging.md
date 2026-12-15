# Packaging and installing a plugin

How a finished plugin is laid out so that it works in both Claude Code and Codex from one folder, and how to install, test and remove it.

Docs read 2026-12-14: Claude Code's plugin manifest reference, Create a plugin, Skills, and Test plugins with evals pages (code.claude.com/docs); OpenAI's Build plugins page (developers.openai.com/plugins/build/plugins) and the Codex Build skills and Plugins pages (learn.chatgpt.com/docs).
Checked on a real machine: the Claude Code command-line install, test and remove steps, on a Mac on 2026-12-13 (live test). Codex and the desktop apps: not yet. Apps change often. If a command here fails, check the app's own help (`claude plugin --help`, or `/plugins` in Codex) and tell the person what changed.

## Layout of a made plugin

```
<plugin-name>/
  .claude-plugin/plugin.json      Claude Code setup file
  .codex-plugin/plugin.json       Codex setup file
  skills/<skill-name>/
    SKILL.md                      the skill
    agents/openai.yaml            Codex display name and when it may start on its own
    references/...                only if the plan has them
    examples/...                  the one or two cleaned examples
    scripts/...                   only if the plan has one
  README.md                       only if publishing or sharing
  LICENSE                         only if publishing
```

Rules:
- Nothing else goes in: no tests, notes, results, caches or hidden system files. Those stay in the work folder, outside the plugin.
- No `bin/` folder at the top. claude.ai and Cowork refuse a plugin that has one.
- The plugin name and skill names use lowercase letters, numbers and hyphens, like `proposal-writer`. A name starting with `claude-` or `anthropic-`, or close to Anthropic's own names, is refused.
- The plugin name in both setup files must match the folder name.
- This one-folder layout is also what claude.ai's plugin upload expects, so the person can zip the folder and upload it there. That upload is untested by Plugin Starter: say so if they try it.

## Claude Code setup file

`.claude-plugin/plugin.json`:

```json
{
  "name": "<plugin-name>",
  "version": "0.1.0",
  "description": "<one sentence: what it does>",
  "author": { "name": "<their name, or a short name they choose>" }
}
```

Add `"license": "MIT"` (or their choice), `"homepage"` and `"repository"` only when publishing. Skills in `skills/` are found without listing them.

## Codex setup file

`.codex-plugin/plugin.json`:

```json
{
  "name": "<plugin-name>",
  "version": "0.1.0",
  "description": "<the same sentence>",
  "author": { "name": "<same as above>" },
  "skills": "./skills/",
  "interface": {
    "displayName": "<Plugin Name In Words>",
    "shortDescription": "<under about 60 characters>",
    "longDescription": "<two or three plain sentences>",
    "developerName": "<their name>",
    "category": "Productivity",
    "capabilities": ["Read", "Write"],
    "defaultPrompt": ["<trigger ask 1>", "<trigger ask 2>"]
  }
}
```

Use `["Read"]` for capabilities if the skill only reads and answers.

## Codex skill card

`skills/<skill-name>/agents/openai.yaml`:

```yaml
interface:
  display_name: "<Skill Name In Words>"
  short_description: "<under about 60 characters>"
  default_prompt: "Use $<skill-name> to <the job in a few words>."
policy:
  allow_implicit_invocation: true
```

Set `allow_implicit_invocation: false` only if the person wants the skill to start by name and never on its own.

## Versions

Start at `0.1.0` in both setup files. Raise the last number on every change (`0.1.1`, `0.1.2`), in both files. `1.0.0` is the person's call. In Claude Code, a set version keeps people on that version until it changes, so always raise it when you change a published plugin.

## Install it locally (after the person's yes)

The work folder for all their plugins (for example `~/my-plugins`) becomes a small local catalog that both apps read. Add one entry per plugin.

`~/my-plugins/.claude-plugin/marketplace.json` (Claude Code):

```json
{
  "name": "my-plugins",
  "owner": { "name": "<their name>" },
  "plugins": [
    { "name": "<plugin-name>", "source": "./<plugin-name>/<plugin-name>", "description": "<one sentence>" }
  ]
}
```

`~/my-plugins/.agents/plugins/marketplace.json` (Codex):

```json
{
  "name": "my-plugins",
  "interface": { "displayName": "My plugins" },
  "plugins": [
    {
      "name": "<plugin-name>",
      "source": { "source": "local", "path": "./<plugin-name>/<plugin-name>" },
      "policy": { "installation": "AVAILABLE", "authentication": "ON_INSTALL" },
      "category": "Productivity"
    }
  ]
}
```

If a catalog file already exists, add the new entry to its list. Never remove their other entries.

**Claude Code:**
- Command line: `claude plugin marketplace add ~/my-plugins`, then `claude plugin install <plugin-name>@my-plugins`. A catalog added from a folder on their computer reads the plugin in place, so later fixes show up after `/reload-plugins` or a new session.
- Inside a session: `/plugin`, add the marketplace from the folder, then install it from the list.
- Check: start a new session and type `/<plugin-name>:` to see the skill.

**Codex:**
- Command line: `codex plugin marketplace add ~/my-plugins`, then run `codex`, type `/plugins`, find the plugin and install it.
- Desktop app: after adding the catalog, open the Plugins tab, find the plugin and install it. Start a new chat to use it.
- Check: start a new session and type `$` (command line) or `@` (desktop app) to see the skill.

The Claude and ChatGPT desktop apps may keep their own plugin lists. Check that the plugin shows up in the app the person actually uses.

## Remove it

- Claude Code: `claude plugin uninstall <plugin-name>@my-plugins`. To drop the catalog too: `claude plugin marketplace remove my-plugins`. Uninstalling can leave a cached copy under `~/.claude/plugins/cache/my-plugins/`; it isn't loaded, and they can delete it.
- Codex: open `/plugins` (command line) or the Plugins tab (desktop), open the plugin and uninstall it. To drop the catalog: `codex plugin marketplace remove my-plugins`.
- Open sessions keep a removed plugin until they're restarted.

## Test without installing

The checker's `trigger` and `compare` commands test a plugin without installing it:
- Claude Code: each test starts a fresh command-line session in a temporary folder that holds a copy of the plugin, loaded with `claude -p --plugin-dir <copy>` for that one session only. The session may read files in that folder. In `compare` it may also write there (`--permission-mode acceptEdits`) and run the plugin's own scripts, each allowed by name. Nothing outside the folder is allowed without asking, and a test session can't ask, so it is refused.
- Codex: each test copies the skill into a temporary folder's `.agents/skills/` and starts `codex exec` in a `work` folder inside it, where Codex still finds the skill but a session looking around its own folder doesn't open it by accident. Test sessions are read-only for `trigger`, and in `compare` they may write in their `work` folder. The temporary folder is deleted afterwards.
- Both apps: files listed under `inputs` in `tests/asks.json` are copied into each session's folder first.

Claude Code also has a full test tool, `claude plugin eval`, that runs prompts with and without a plugin and checks whether a skill started. It's useful for bigger test suites. Its reports are published to claude.ai unless `--no-publish` is passed, so always pass `--no-publish`, and keep its `evals/` folder out of the installed plugin.

## Publishing (only when the person asks)

For a public GitHub repo, the repo root can hold the plugin itself, with both catalog files listing `"./"` as the source, or hold several plugins in folders. Then others install with `claude plugin marketplace add <owner>/<repo>` and `codex plugin marketplace add <owner>/<repo>`. Add a README with those steps, how to start the skill by name, and the licence. Creating the public repo and pushing to it are the person's steps, done only after their yes.
