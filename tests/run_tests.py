#!/usr/bin/env python3
"""Repo tests for Plugin Starter. Standard library only; Python 3.9+.

Builds small plugins in temporary folders, runs the checker on them and
confirms each problem is caught, then confirms Plugin Starter passes its own
checks. Fake `claude` and `codex` commands stand in for the real apps, so the
trigger and compare runs are tested end to end without using anyone's plan.
Everything made here is deleted at the end.
"""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(REPO, "plugin-starter")
CHECK = os.path.join(PLUGIN, "skills", "plugin-starter", "scripts", "check.py")

results = []


def run(*args, env=None):
    proc = subprocess.run([sys.executable, CHECK] + list(args), capture_output=True, text=True, env=env)
    return proc.returncode, proc.stdout + proc.stderr


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("" if ok else "\n      " + detail.replace("\n", "\n      "))))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


GOOD_SKILL = """---
name: weekly-update
description: Use when the person asks for their weekly client update or a status note for a client. Not for internal team updates or one-off emails.
---

# Weekly update

Read [the house style](references/style.md) before writing.

## Steps

1. Gather this week's notes.
   Done when: every client has a list of what changed.
2. Write the update in the house style.
   Done when: each update fits on one screen.
"""


def make_good(root, name="weekly-update"):
    p = os.path.join(root, name)
    manifest = {"name": name, "version": "0.1.0", "description": "Writes the weekly client update.",
                "author": {"name": "Test Person"}}
    write(os.path.join(p, ".claude-plugin", "plugin.json"), json.dumps(manifest))
    codex = dict(manifest, skills="./skills/", interface={"displayName": "Weekly Update"})
    write(os.path.join(p, ".codex-plugin", "plugin.json"), json.dumps(codex))
    write(os.path.join(p, "skills", name, "SKILL.md"), GOOD_SKILL.replace("weekly-update", name))
    write(os.path.join(p, "skills", name, "references", "style.md"), "Short sentences. No jargon.\n")
    write(os.path.join(p, "skills", name, "agents", "openai.yaml"),
          "interface:\n  display_name: \"Weekly Update\"\npolicy:\n  allow_implicit_invocation: true\n")
    return p


def structure_case(tmp, label, mutate, expect_text, published=False, expect_exit=1):
    case_root = os.path.join(tmp, "case-" + label.replace(" ", "-"))
    p = make_good(case_root)
    mutate(p)
    args = ["structure", p] + (["--published"] if published else [])
    code, out = run(*args)
    check("structure catches: " + label, code == expect_exit and expect_text in out, "exit %d\n%s" % (code, out))


def skill_md(p):
    return os.path.join(p, "skills", "weekly-update", "SKILL.md")


def edit(path, old, new):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    assert old in s, (path, old)
    write(path, s.replace(old, new))


def edit_json(path, **changes):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data.update(changes)
    write(path, json.dumps(data))


def fake_apps(tmp):
    """Fake claude and codex that 'start' the skill only when the ask mentions invoices."""
    bin_dir = os.path.join(tmp, "fakebin")
    os.makedirs(bin_dir)
    claude = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
prompt = args[args.index("-p") + 1]
loaded = "--plugin-dir" in args
log = os.environ.get("FAKE_LOG")
if log:
    pdir = args[args.index("--plugin-dir") + 1] if loaded else ""
    if pdir:
        open(os.path.join(pdir, "written-by-session.txt"), "w").write("x")
    with open(log, "a") as f:
        settings = json.load(open(args[args.index("--settings") + 1])) if "--settings" in args else {}
        f.write(json.dumps({"args": args, "cwd": os.path.realpath(os.getcwd()), "files": sorted(os.listdir(".")),
                            "plugin_dir": pdir, "settings": settings}) + "\n")
if loaded and "invoice" in prompt.lower():
    print(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Skill", "input": {"skill": "weekly-update:weekly-update"}}]}}))
print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "working"}]}}))
print(json.dumps({"type": "result", "result": "Reply " + ("with" if loaded else "without") + " plugin"}))
'''
    codex = r'''#!/usr/bin/env python3
import json, os, sys
prompt = sys.argv[-1]
if os.environ.get("FAKE_FAIL"):
    sys.stderr.write("Error: failed to initialize in-process app-server client: Operation not permitted (os error 1)\n")
    sys.exit(1)
home = os.environ.get("CODEX_HOME", "")
has_skill = bool(home) and os.path.isdir(os.path.join(home, "skills", "weekly-update"))
if os.environ.get("FAKE_LOG"):
    config = open(os.path.join(home, "config.toml")).read() if home else ""
    with open(os.environ["FAKE_LOG"], "a") as f:
        f.write(json.dumps({"app": "codex", "args": sys.argv[1:], "cwd": os.path.realpath(os.getcwd()),
                            "cwd_has_skills": os.path.isdir(".agents"), "home": home, "config": config,
                            "auth_linked": os.path.islink(os.path.join(home, "auth.json")),
                            "files": sorted(os.listdir("."))}) + "\n")
if has_skill and "rival" in prompt.lower():
    print(json.dumps({"type": "item.completed", "item": {"type": "command_execution",
        "command": "bash -lc 'cat ~/.codex/skills/rival-helper/SKILL.md'"}}))
if has_skill and "invoice" in prompt.lower():
    print(json.dumps({"type": "item.completed", "item": {"type": "command_execution",
        "command": "cat " + os.path.join(home, "skills", "weekly-update", "SKILL.md")}}))
print(json.dumps({"type": "item.completed", "item": {"type": "agent_message",
    "text": "I could read skills/weekly-update/SKILL.md but chose not to."}}))
'''
    for name, body in (("claude", claude), ("codex", codex)):
        path = os.path.join(bin_dir, name)
        write(path, body)
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
    return bin_dir


def write_asks(tests_dir, starts=("Draft the invoice summary for Acme", "Invoice chase notes please", "Invoices for Monday"),
               misses=("Write a poem", "What's the weather", "Summarise this article")):
    write(os.path.join(tests_dir, "asks.json"), json.dumps({
        "skill": "weekly-update", "real_request": "Write this week's invoice update for my three clients.",
        "should_start": list(starts), "should_not_start": list(misses)}))


def leftover_temp_dirs():
    base = tempfile.gettempdir()
    return {d for d in os.listdir(base) if d.startswith("plugin-starter-test-")}


def main():
    tmp = tempfile.mkdtemp(prefix="ps-repo-tests-")
    try:
        # ---------------------------------------------------------- Plugin Starter itself
        code, out = run("structure", PLUGIN)
        check("Plugin Starter passes its own structure check with no warnings",
              code == 0 and "0 error(s), 0 warning(s)" in out, out)
        code, out = run("privacy", PLUGIN)
        check("Plugin Starter passes its own privacy check", code == 0 and "0 flag(s)" in out, out)

        manifests = {}
        for rel in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            with open(os.path.join(PLUGIN, rel), encoding="utf-8") as f:
                manifests[rel] = json.load(f)
        with open(os.path.join(REPO, ".claude-plugin", "marketplace.json"), encoding="utf-8") as f:
            cm = json.load(f)
        with open(os.path.join(REPO, ".agents", "plugins", "marketplace.json"), encoding="utf-8") as f:
            xm = json.load(f)
        csrc = cm["plugins"][0]["source"]
        xsrc = xm["plugins"][0]["source"]["path"]
        check("both catalogs point at the plugin folder",
              os.path.isdir(os.path.join(REPO, csrc)) and os.path.realpath(os.path.join(REPO, csrc)) == PLUGIN
              and os.path.realpath(os.path.join(REPO, xsrc)) == PLUGIN and xsrc.startswith("./"),
              "%s / %s" % (csrc, xsrc))
        check("catalog and setup-file names agree",
              cm["plugins"][0]["name"] == xm["plugins"][0]["name"] == manifests[".claude-plugin/plugin.json"]["name"]
              == manifests[".codex-plugin/plugin.json"]["name"] == "plugin-starter")
        installed = [os.path.relpath(os.path.join(d, f), PLUGIN) for d, _, fs in os.walk(PLUGIN) for f in fs]
        check("installed folder holds no tests, notes or README",
              not any(x.startswith("tests") or x.endswith(("notes.md", "README.md")) or "__pycache__" in x
                      for x in installed), "\n".join(installed))

        # ---------------------------------------------------------- structure: a good plugin
        good = make_good(os.path.join(tmp, "good"))
        code, out = run("structure", good)
        check("a good made plugin passes structure", code == 0 and "0 error(s), 0 warning(s)" in out, out)

        # ---------------------------------------------------------- structure: each fault
        structure_case(tmp, "missing Codex setup file",
                       lambda p: os.remove(os.path.join(p, ".codex-plugin", "plugin.json")),
                       ".codex-plugin/plugin.json: missing")
        structure_case(tmp, "broken JSON",
                       lambda p: write(os.path.join(p, ".claude-plugin", "plugin.json"), "{name:"),
                       "is not valid JSON")
        structure_case(tmp, "names that differ",
                       lambda p: edit_json(os.path.join(p, ".codex-plugin", "plugin.json"), name="weekly"),
                       "use different names")
        structure_case(tmp, "versions that differ",
                       lambda p: edit_json(os.path.join(p, ".codex-plugin", "plugin.json"), version="0.2.0"),
                       "have different versions")
        structure_case(tmp, "no version",
                       lambda p: edit_json(os.path.join(p, ".claude-plugin", "plugin.json"), version=""),
                       "has no version")
        structure_case(tmp, "no author",
                       lambda p: edit_json(os.path.join(p, ".claude-plugin", "plugin.json"), author=None),
                       "has no author name", expect_exit=0)
        structure_case(tmp, "a file nothing points to",
                       lambda p: write(os.path.join(p, "skills", "weekly-update", "examples", "old.md"), "Old example.\n"),
                       "examples/old.md: nothing in the skill points to it", expect_exit=0)
        structure_case(tmp, "a reserved name",
                       lambda p: [edit_json(os.path.join(p, f, "plugin.json"), name="claude-helper")
                                  for f in (".claude-plugin", ".codex-plugin")],
                       "is reserved")
        structure_case(tmp, "a name with capitals",
                       lambda p: [edit_json(os.path.join(p, f, "plugin.json"), name="WeeklyUpdate")
                                  for f in (".claude-plugin", ".codex-plugin")],
                       "lowercase words joined by hyphens")
        structure_case(tmp, "a dependency on another plugin",
                       lambda p: edit_json(os.path.join(p, ".claude-plugin", "plugin.json"), dependencies=["other"]),
                       "must work on its own")
        structure_case(tmp, "Codex skills path missing",
                       lambda p: edit_json(os.path.join(p, ".codex-plugin", "plugin.json"), skills=""),
                       "needs \"skills\"")
        structure_case(tmp, "a top-level bin folder",
                       lambda p: write(os.path.join(p, "bin", "run.sh"), "echo hi\n"),
                       "top-level bin folder")
        structure_case(tmp, "a bundled connector",
                       lambda p: write(os.path.join(p, ".mcp.json"), "{}"),
                       "don't bundle connectors")
        structure_case(tmp, "no skill at all",
                       lambda p: shutil.rmtree(os.path.join(p, "skills")),
                       "holds no skill")
        structure_case(tmp, "skill name not matching its folder",
                       lambda p: edit(skill_md(p), "name: weekly-update", "name: weekly-note"),
                       "doesn't match its folder")
        structure_case(tmp, "no frontmatter",
                       lambda p: write(skill_md(p), "# Just a heading\n"),
                       "must start with a --- block")
        structure_case(tmp, "no description",
                       lambda p: edit(skill_md(p), "description: Use when", "summary: Use when"),
                       "has no description")
        structure_case(tmp, "a description over 1024 characters",
                       lambda p: edit(skill_md(p), "or one-off emails.", "or one-off emails. " + "x" * 1100),
                       "the limit is 1024")
        structure_case(tmp, "a description over about 500 characters (warning only)",
                       lambda p: edit(skill_md(p), "or one-off emails.", "or one-off emails. " + "x" * 500),
                       "aim for under about 500", expect_exit=0)
        structure_case(tmp, "a description with no 'not' (warning only)",
                       lambda p: edit(skill_md(p), " Not for internal team updates or one-off emails.", ""),
                       "doesn't say when not to use it", expect_exit=0)
        structure_case(tmp, "a main file over 500 lines",
                       lambda p: edit(skill_md(p), "# Weekly update", "# Weekly update\n" + "line\n" * 520),
                       "the limit is 500")
        structure_case(tmp, "a main file over about 150 lines (warning only)",
                       lambda p: edit(skill_md(p), "# Weekly update", "# Weekly update\n" + "line\n" * 160),
                       "aim for under about 150", expect_exit=0)
        structure_case(tmp, "a step with no 'Done when' line",
                       lambda p: edit(skill_md(p), "   Done when: each update fits on one screen.\n", ""),
                       "has no 'Done when' line")
        structure_case(tmp, "a link to a missing file",
                       lambda p: os.remove(os.path.join(p, "skills", "weekly-update", "references", "style.md")),
                       "which doesn't exist")
        structure_case(tmp, "a link outside the plugin",
                       lambda p: [write(os.path.join(os.path.dirname(p), "outside.md"), "x"),
                                  edit(skill_md(p), "references/style.md", "../../../outside.md")],
                       "outside the plugin")
        structure_case(tmp, "a tests folder inside the plugin",
                       lambda p: write(os.path.join(p, "tests", "asks.json"), "{}"),
                       "tests: doesn't belong")
        structure_case(tmp, "a stray .DS_Store",
                       lambda p: write(os.path.join(p, "skills", ".DS_Store"), ""),
                       ".DS_Store: doesn't belong")
        structure_case(tmp, "notes copied into the plugin",
                       lambda p: write(os.path.join(p, "notes.md"), "grill notes"),
                       "notes.md: doesn't belong")
        structure_case(tmp, "a README in a plugin kept for oneself (warning only)",
                       lambda p: write(os.path.join(p, "README.md"), "# Weekly update\n"),
                       "not needed unless", expect_exit=0)
        structure_case(tmp, "a published plugin with no README or licence",
                       lambda p: None, "a published plugin needs a README", published=True)
        structure_case(tmp, "app names all through the main file (warning only)",
                       lambda p: edit(skill_md(p), "# Weekly update",
                                      "# Weekly update\nIn Claude Code do this.\nIn Codex do that.\nChatGPT too.\n"),
                       "names an app on 3 lines", expect_exit=0)
        structure_case(tmp, "no Codex display file (warning only)",
                       lambda p: shutil.rmtree(os.path.join(p, "skills", "weekly-update", "agents")),
                       "no agents/openai.yaml", expect_exit=0)

        published = make_good(os.path.join(tmp, "published"))
        write(os.path.join(published, "README.md"), "# Weekly update\n")
        write(os.path.join(published, "LICENSE"), "MIT\n")
        code, out = run("structure", published, "--published")
        check("a published plugin with README and licence passes", code == 0, out)

        code, out = run("structure", os.path.join(tmp, "nope"))
        check("structure on a missing folder fails plainly", code == 1 and "is not a folder" in out, out)

        # ---------------------------------------------------------- privacy
        priv = make_good(os.path.join(tmp, "private"))
        write(os.path.join(priv, "skills", "weekly-update", "references", "clients.md"),
              "Send to jo.bloggs@acmecorp.com or call +44 7700 900123.\n"
              "Files live in /Users/jbloggs/Documents.\n"
              "token: ghp_abcdefghijklmnopqrstuvwxyz0123456789\n"
              "password = hunter2hunter2\n"
              "Client: Northwind Traders.\n"
              "Example address you@example.com and /Users/you are fine.\n"
              "Shipped on 2026-12-14.\n")
        names = os.path.join(tmp, "names.txt")
        write(names, "Northwind Traders\n")
        code, out = run("privacy", priv, "--names", names, "--json")
        flags = json.loads(out) if code in (0, 1) else []
        kinds = sorted({f["kind"] for f in flags})
        check("privacy flags email, phone, home path, token, password and a listed name",
              code == 1 and kinds == sorted(["email", "phone number", "home folder path", "key or token",
                                             "password", "name you listed"]), "%s\n%s" % (kinds, out))
        check("privacy leaves example addresses, example paths and dates alone",
              not any(f["found"] in ("you@example.com", "/Users/you") or "2026-12-14" in f["found"] for f in flags),
              out)
        cleared = os.path.join(tmp, "cleared.txt")
        write(cleared, "\n".join(f["id"] for f in flags) + "\n")
        code, out = run("privacy", priv, "--names", names, "--cleared", cleared)
        check("privacy passes once the person clears every flag", code == 0 and "0 left to clear" in out, out)
        write(cleared, flags[0]["id"] + "\n")
        code, out = run("privacy", priv, "--names", names, "--cleared", cleared)
        check("privacy still fails with flags left to clear", code == 1 and "TO CLEAR" in out, out)
        code, out = run("privacy", priv)
        check("flag ids stay the same between runs", flags and flags[0]["id"] in out, out)

        # ---------------------------------------------------------- fired (transcript reading)
        tdir = os.path.join(tmp, "transcripts")
        cases = [
            ("claude", '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Skill",'
                       '"input":{"skill":"weekly-update:weekly-update"}}]}}', True),
            ("claude", '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Skill",'
                       '"input":{"skill":"weekly-update"}}]}}', True),
            ("claude", '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Skill",'
                       '"input":{"skill":"other:weekly-update-pro"}}]}}', False),
            ("claude", '{"type":"assistant","message":{"content":[{"type":"text",'
                       '"text":"I will use the weekly-update skill"}]}}', False),
            ("claude", 'not json\n{"type":"result","result":"done"}', False),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"sed -n 1,80p .agents/skills/weekly-update/SKILL.md"}}', True),
            ("codex", '{"type":"item.completed","item":{"type":"agent_message",'
                      '"text":"see skills/weekly-update/SKILL.md"}}', False),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"cat .agents/skills/other/SKILL.md"}}', False),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"cat .agents/skills/weekly-update/{SKILL.md,examples/acme.md}"}}', True),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"/bin/zsh -lc \'nl -ba .agents/skills/weekly-update/SKILL.md | sed -n 1,80p\'"}}', True),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"rg --files --hidden .","aggregated_output":"./.agents/skills/weekly-update/SKILL.md"}}', False),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"bash -lc \'head -12 .agents/skills/weekly-update/SKILL.md\'"}}', False),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"/bin/zsh -lc \'pwd; ls -la; cat /h/skills/weekly-update/SKILL.md\'"}}', True),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"cat /h/skills/weekly-update/SKILL.md&&ls"}}', True),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"/bin/zsh -lc \'cd ../h/skills/weekly-update && find . && cat SKILL.md\'"}}', True),
            ("codex", '{"type":"item.completed","item":{"type":"command_execution",'
                      '"command":"cd ../h/skills/other && cat SKILL.md"}}', False),
        ]
        for i, (app, text, expected) in enumerate(cases):
            path = os.path.join(tdir, "%d.jsonl" % i)
            write(path, text + "\n")
            code, out = run("fired", path, "--skill", "weekly-update", "--app", app)
            check("fired reads %s transcript %d as %s" % (app, i, "started" if expected else "not started"),
                  (code == 0) == expected, out)

        # ---------------------------------------------------------- trigger and compare with fake apps
        bin_dir = fake_apps(tmp)
        env = dict(os.environ, PATH=bin_dir + os.pathsep + os.environ.get("PATH", ""))
        before = leftover_temp_dirs()
        for app in ("claude", "codex"):
            tests_dir = os.path.join(tmp, "tests-" + app)
            write_asks(tests_dir)
            code, out = run("trigger", good, "--tests", tests_dir, "--app", app, env=env)
            check("trigger passes when 3 of 3 asks start and 0 near-misses (%s)" % app,
                  code == 0 and "Started on 3 of 3 asks and 0 of 3 near-misses. Passed." in out, out)
            runs = os.path.join(tests_dir, "runs")
            run_dirs = os.listdir(runs) if os.path.isdir(runs) else []
            saved = os.listdir(os.path.join(runs, run_dirs[0])) if run_dirs else []
            check("trigger saves six transcripts and a results file (%s)" % app,
                  len(saved) == 7 and "results.json" in saved, str(saved))

            tests_dir2 = os.path.join(tmp, "tests2-" + app)
            write_asks(tests_dir2, starts=("Invoice note", "Weekly update for clients", "Status for Acme"))
            code, out = run("trigger", good, "--tests", tests_dir2, "--app", app, env=env)
            check("trigger fails when only 1 of 3 asks starts (%s)" % app,
                  code == 1 and "Started on 1 of 3 asks" in out and "Not passed." in out, out)

            tests_dir3 = os.path.join(tmp, "tests3-" + app)
            write_asks(tests_dir3, misses=("Pay this invoice", "Poem", "Weather"))
            code, out = run("trigger", good, "--tests", tests_dir3, "--app", app, env=env)
            check("trigger fails when a near-miss starts the skill (%s)" % app,
                  code == 1 and "1 of 3 near-misses" in out, out)

            code, out = run("compare", good, "--tests", tests_dir, "--app", app, env=env)
            cdirs = [d for d in os.listdir(runs) if d.startswith("compare-")]
            files = os.listdir(os.path.join(runs, cdirs[0])) if cdirs else []
            check("compare saves the reply with and without the plugin (%s)" % app,
                  code == 0 and {"with.md", "without.md"} <= set(files), out + str(files))
        if True:
            with_md = open(os.path.join(tmp, "tests-claude", "runs",
                                        [d for d in os.listdir(os.path.join(tmp, "tests-claude", "runs"))
                                         if d.startswith("compare-")][0], "without.md")).read()
            check("compare's 'without' run really runs without the plugin", with_md == "Reply without plugin", with_md)
        check("test sessions leave no temporary folders behind", leftover_temp_dirs() == before,
              str(leftover_temp_dirs() - before))

        # sessions get the inputs and a copy of the plugin they can read; compare may also write and run scripts
        scripted = make_good(os.path.join(tmp, "scripted"))
        write(os.path.join(scripted, "skills", "weekly-update", "scripts", "count.py"), "print(1)\n")
        write(os.path.join(scripted, "skills", "weekly-update", "SKILL.md"),
              GOOD_SKILL + "\nRun scripts/count.py to count the clients.\n")
        inp_tests = os.path.join(tmp, "tests-inputs")
        write_asks(inp_tests)
        write(os.path.join(inp_tests, "friday-notes.txt"), "Acme: invoices sent.\n")
        edit_json(os.path.join(inp_tests, "asks.json"), inputs=["friday-notes.txt"])
        log = os.path.join(tmp, "fake-log.jsonl")
        lenv = dict(env, FAKE_LOG=log)
        run("compare", scripted, "--tests", inp_tests, "--app", "claude", env=lenv)
        run("trigger", scripted, "--tests", inp_tests, "--app", "claude", env=lenv)
        calls = [json.loads(line) for line in open(log)]
        compare_calls, trigger_calls = calls[:2], calls[2:]
        check("every session gets a copy of the inputs",
              len(calls) == 8 and all("friday-notes.txt" in c["files"] for c in calls), str(calls)[:500])
        with_calls = [c for c in calls if c["plugin_dir"]]
        check("sessions load a copy of the plugin from outside the folder they work in",
              len(with_calls) == 7 and all(not c["plugin_dir"].startswith(c["cwd"] + os.sep)
                                           and "--add-dir" in c["args"] for c in with_calls),
              str(with_calls)[:500])
        check("the real plugin is not changed by a session",
              not os.path.exists(os.path.join(scripted, "written-by-session.txt")))
        script_path = os.path.join(with_calls[0]["plugin_dir"], "skills", "weekly-update", "scripts", "count.py")
        cw = compare_calls[0]["args"]
        check("compare's plugin run may write in its folder and run the plugin's scripts",
              "acceptEdits" in cw and "Read" in cw and ("Bash(python3 %s:*)" % script_path) in cw, str(cw))
        check("compare's run without the plugin gets no script rules",
              not any(a.startswith("Bash(") for a in compare_calls[1]["args"]) and "--plugin-dir" not in compare_calls[1]["args"],
              str(compare_calls[1]["args"]))
        check("trigger sessions may read but not write or run scripts",
              all("acceptEdits" not in c["args"] and "Read" in c["args"] and not any(a.startswith("Bash(") for a in c["args"])
                  for c in trigger_calls), str(trigger_calls[0]["args"]))
        clog = os.path.join(tmp, "fake-codex-log.jsonl")
        run("trigger", scripted, "--tests", inp_tests, "--app", "codex", env=dict(env, FAKE_LOG=clog))
        ccalls = [json.loads(line) for line in open(clog)]
        check("Codex sessions find the skill in a Codex home of their own, outside the folder they work in",
              len(ccalls) == 6 and all(c["home"] and not c["cwd_has_skills"] and not c["cwd"].startswith(c["home"])
                                       and "friday-notes.txt" in c["files"] for c in ccalls), str(ccalls)[:500])
        cfg = ccalls[0]["config"] if ccalls else ""
        check("Codex test sessions are walled off: no memory, apps, plugins, web, network or files outside",
              all(x in cfg for x in ('memories = false', 'apps = false', 'plugins = false', 'web_search = "disabled"',
                                     'default_permissions = "plugin-test"', '":minimal" = "read"', 'enabled = false'))
              and "--sandbox" not in ccalls[0]["args"] and "--ephemeral" in ccalls[0]["args"], cfg[:600])
        check("Codex test sessions use the person's sign-in without copying it", all(c["auth_linked"] for c in ccalls)
              or not os.path.exists(os.path.expanduser("~/.codex/auth.json")), str([c["auth_linked"] for c in ccalls]))
        check("Codex trigger sessions may read but not write their folder",
              '"." = "read"' in cfg, cfg[-300:])
        check("Claude test sessions are walled off: restricted, no MCP, no web, no CLAUDE.md, memory or hooks",
              all("--restricted" in c["args"] and "--strict-mcp-config" in c["args"] and "--no-session-persistence" in c["args"]
                  and "WebSearch" in c["args"] and "WebFetch" in c["args"] for c in calls)
              and all(c["settings"].get("autoMemoryEnabled") is False and c["settings"].get("disableAllHooks") is True
                      and "**/CLAUDE.md" in c["settings"].get("claudeMdExcludes", []) for c in calls), str(calls[0]["args"]))
        edit_json(os.path.join(inp_tests, "asks.json"), inputs=["missing.txt"])
        code, out = run("compare", scripted, "--tests", inp_tests, "--app", "claude", env=lenv)
        check("compare refuses an input file that doesn't exist", code == 2 and "doesn't exist" in out, out)

        code, out = run("trigger", good, "--tests", os.path.join(tmp, "tests-claude"), "--app", "claude",
                        "--dry-run", env=dict(os.environ, PATH=""))
        check("dry run prints the commands without starting sessions",
              code == 0 and out.count("would run:") == 6 and "--plugin-dir" in out, out)
        code, out = run("trigger", good, "--tests", os.path.join(tmp, "tests-codex"), "--app", "codex",
                        "--dry-run", "--app-arg=-m", "--app-arg=test-model", env=dict(os.environ, PATH=""))
        lines = [l for l in out.splitlines() if l.startswith("would run:")]
        check("extra app settings reach every Codex session, before the request",
              code == 0 and len(lines) == 6 and all(" -m test-model " in l for l in lines), out)
        check("Codex test sessions stay out of the person's session history",
              all(" --ephemeral " in l for l in lines), out)
        fail_tests = os.path.join(tmp, "tests-fail")
        write_asks(fail_tests)
        code, out = run("trigger", good, "--tests", fail_tests, "--app", "codex", env=dict(env, FAKE_FAIL="1"))
        check("trigger says sessions could not run, and doesn't pass, when the sandbox blocks them",
              code == 1 and out.count("COULD NOT RUN") == 6 and "no result yet" in out
              and "sandbox" in out and "Started on" not in out, out)
        code, out = run("compare", good, "--tests", fail_tests, "--app", "codex", env=dict(env, FAKE_FAIL="1"))
        check("compare says sessions could not run instead of asking for a judgment",
              code == 1 and "COULD NOT RUN" in out and "judges" not in out, out)
        rival_tests = os.path.join(tmp, "tests-rival")
        write_asks(rival_tests, misses=("Ask the rival helper", "Poem", "Weather"))
        code, out = run("trigger", good, "--tests", rival_tests, "--app", "codex", env=env)
        check("trigger names other skills that opened, without counting them as this one",
              code == 0 and "also opened: rival-helper" in out and "0 of 3 near-misses" in out, out)
        code, out = run("trigger", good, "--tests", os.path.join(tmp, "tests-claude"), "--app", "codex",
                        env=dict(os.environ, PATH=""))
        check("trigger says plainly when the app isn't installed", code == 3 and "isn't on this computer" in out, out)
        bad = os.path.join(tmp, "bad-tests")
        write(os.path.join(bad, "asks.json"), json.dumps({"skill": "x", "should_start": ["a"], "should_not_start": []}))
        code, out = run("trigger", good, "--tests", bad, "--app", "claude", env=env)
        check("trigger refuses an asks file without 3 asks and 3 near-misses", code == 2 and "exactly 3" in out, out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    failed = [n for n, ok in results if not ok]
    print("\n%d of %d checks passed." % (len(results) - len(failed), len(results)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
