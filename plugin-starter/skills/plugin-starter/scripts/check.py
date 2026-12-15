#!/usr/bin/env python3
"""Plugin Starter's checker for the plugins it makes.

Commands:
  structure PLUGIN [--published] [--json]
      Checks the layout, both setup files, each skill's description and length,
      "Done when" lines, links and files that don't belong. Free and quick.
  privacy PLUGIN [--names FILE] [--cleared FILE] [--json]
      Flags emails, phone numbers, keys, passwords, home-folder paths and any
      names listed in FILE. Each flag has an id; ids listed in the --cleared
      file count as cleared by the person. Free and quick.
  trigger PLUGIN --tests DIR --app claude|codex [--dry-run] [--timeout S]
      Starts one fresh session per ask in DIR/asks.json and counts whether the
      skill started. Passes at 2 or more of 3 asks and 0 of 3 near-misses.
      Uses the person's plan.
  compare PLUGIN --tests DIR --app claude|codex [--dry-run] [--timeout S]
      Runs DIR/asks.json's real_request in two fresh sessions, with and without
      the plugin, and saves both replies for the person to judge. Uses their plan.

  Each session runs in a new temporary folder that holds a copy of the files
  listed in asks.json's optional "inputs" (paths relative to DIR), and, for a
  run with the plugin, a copy of the plugin. The session may read files there.
  In compare it may also write there and run the plugin's own scripts. It can't
  change the real plugin or the person's files. The folder is deleted after.
  Sessions are walled off from the person's own setup: no memory, MCP servers,
  connectors, web, hooks, CLAUDE.md or other skills and plugins, and no files
  outside the session's folder. Codex sessions get a Codex home of their own.
  fired TRANSCRIPT --skill NAME --app claude|codex
      Says whether a saved session transcript shows the skill starting.

Exit codes: 0 passed, 1 failed, 2 bad input, 3 app not found.
Needs Python 3.9 or newer and nothing else.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RESERVED_PREFIXES = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")
RESERVED_NAMES = {"claude", "anthropic", "anthropics", "claude-code", "claude-mods"}
APP_NAMES_RE = re.compile(r"\b(Claude|ChatGPT|Codex|Gemini|Copilot|Cursor)\b")
JUNK_NAMES = {".DS_Store", "Thumbs.db", "__pycache__", ".env", ".git", "node_modules",
              "tests", "test", "evals", ".pytest_cache", ".venv"}
ROOT_ONLY_JUNK = {"notes.md", "plan.md"}  # the work folder's files, if copied into the plugin
JUNK_SUFFIXES = (".pyc", ".log", ".tmp", ".bak", ".swp")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
TEXT_SUFFIXES = (".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh", ".js", ".ts",
                 ".csv", ".html", ".css", ".toml", ".xml", ".svg")


# ---------------------------------------------------------------- helpers

def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def load_json(path, problems, label):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        problems.append(("error", label, "missing"))
        return None
    except json.JSONDecodeError as e:
        problems.append(("error", label, "is not valid JSON: %s" % e))
        return None
    if not isinstance(data, dict):
        problems.append(("error", label, "must be a JSON object"))
        return None
    return data


def parse_frontmatter(text):
    """Returns (fields, body_start_line) or (None, 0). Handles simple key: value
    lines, which is all a skill's frontmatter needs."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, 0
    fields = {}
    key = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return fields, i + 1
        m = re.match(r"^([A-Za-z0-9_-]+):\s?(.*)$", line)
        if m:
            key = m.group(1)
            val = m.group(2).strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            fields[key] = val
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return None, 0


def check_name(name, label, problems):
    if not isinstance(name, str) or not name:
        problems.append(("error", label, "has no name"))
        return
    if not NAME_RE.match(name):
        problems.append(("error", label, "name '%s' must be lowercase words joined by hyphens" % name))
    if len(name) > 64:
        problems.append(("error", label, "name is longer than 64 characters"))
    if name in RESERVED_NAMES or name.startswith(RESERVED_PREFIXES):
        problems.append(("error", label, "name '%s' is reserved for the app makers' own plugins" % name))


def walk_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for fn in sorted(filenames):
            yield os.path.join(dirpath, fn)


# ---------------------------------------------------------------- structure

def done_when_problems(text, rel):
    """In any section whose heading mentions Steps, each numbered item or ###
    heading must have a 'Done when' line before the next one."""
    out = []
    lines = text.splitlines()
    in_steps = False
    current = None  # (line_no, title, has_done)
    in_code = False

    def close():
        if current and not current[2]:
            out.append(("error", "%s:%d" % (rel, current[0]),
                        "step '%s' has no 'Done when' line" % current[1][:60]))

    for i, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        h2 = re.match(r"^##\s+(.*)", line)
        if h2 and not line.startswith("###"):
            close()
            current = None
            in_steps = "step" in h2.group(1).lower()
            continue
        if not in_steps:
            continue
        h3 = re.match(r"^###\s+(.*)", line)
        num = re.match(r"^(\d+)\.\s+(.*)", line)
        if h3 or num:
            close()
            current = [i, (h3 or num).group(h3 and 1 or 2), False]
            continue
        if current and re.search(r"\bdone when\b", line, re.I):
            current[2] = True
    close()
    return out


def unused_file_problems(skill_dir, plugin_root):
    """A file in the skill that no other file in the skill mentions is never
    opened, so it only adds weight. SKILL.md and agents/openai.yaml are always used."""
    files = [p for p in walk_files(skill_dir)
             if os.path.basename(p) not in JUNK_NAMES and not p.endswith(JUNK_SUFFIXES)]
    texts = {p: read_text(p) for p in files if p.lower().endswith(TEXT_SUFFIXES)}
    out = []
    for path in files:
        rel_skill = os.path.relpath(path, skill_dir).replace(os.sep, "/")
        if rel_skill in ("SKILL.md", "agents/openai.yaml"):
            continue
        base = os.path.basename(path)
        mentioned = any(rel_skill in text or base in text for other, text in texts.items() if other != path)
        if not mentioned:
            out.append(("warning", os.path.relpath(path, plugin_root),
                        "nothing in the skill points to it, so it is never opened; link it from a step or remove it"))
    return out


def check_skill(skill_dir, plugin_root, problems):
    rel_dir = os.path.relpath(skill_dir, plugin_root)
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        problems.append(("error", rel_dir, "has no SKILL.md"))
        return
    rel = os.path.relpath(skill_md, plugin_root)
    text = read_text(skill_md)
    fields, body_start = parse_frontmatter(text)
    if fields is None:
        problems.append(("error", rel, "must start with a --- block holding name and description"))
        return
    name = fields.get("name", "")
    check_name(name, rel, problems)
    folder = os.path.basename(skill_dir)
    if name and name != folder:
        problems.append(("error", rel, "name '%s' doesn't match its folder '%s'" % (name, folder)))
    desc = fields.get("description", "")
    if not desc:
        problems.append(("error", rel, "has no description"))
    else:
        if len(desc) > 1024:
            problems.append(("error", rel, "description is %d characters; the limit is 1024" % len(desc)))
        elif len(desc) > 500:
            problems.append(("warning", rel, "description is %d characters; aim for under about 500" % len(desc)))
        if not re.match(r"^\s*use\b", desc, re.I):
            problems.append(("warning", rel, "description should open with when to use it ('Use when ...')"))
        if not re.search(r"\bnot\b", desc, re.I):
            problems.append(("warning", rel, "description doesn't say when not to use it"))
    n_lines = len(text.splitlines())
    if n_lines > 500:
        problems.append(("error", rel, "is %d lines; the limit is 500" % n_lines))
    elif n_lines > 150:
        problems.append(("warning", rel, "is %d lines; aim for under about 150 and move detail into reference files" % n_lines))
    if not os.path.isfile(os.path.join(skill_dir, "agents", "openai.yaml")):
        problems.append(("warning", rel_dir, "has no agents/openai.yaml, so Codex shows no display name for it"))
    problems.extend(unused_file_problems(skill_dir, plugin_root))
    for path in walk_files(skill_dir):
        if not path.endswith(".md"):
            continue
        prel = os.path.relpath(path, plugin_root)
        ptext = read_text(path)
        problems.extend(done_when_problems(ptext, prel))
        if os.path.basename(path) == "SKILL.md":
            app_lines = [ln for ln, line in enumerate(ptext.splitlines(), start=1)
                         if APP_NAMES_RE.search(line)
                         and not re.match(r"^\s*(>\s*)?(-\s*)?(\*\*)?note\b", line, re.I)]
            if len(app_lines) > 2:
                problems.append(("warning", prel, "names an app on %d lines (%s); write the steps for any app "
                                 "and keep app names to short notes where apps differ"
                                 % (len(app_lines), ", ".join(map(str, app_lines[:6])))))
        for target in LINK_RE.findall(ptext):
            if re.match(r"^[a-z]+:", target, re.I) or target.startswith("#"):
                continue
            target_path = os.path.normpath(os.path.join(os.path.dirname(path), target.split("#")[0]))
            if not os.path.exists(target_path):
                problems.append(("error", prel, "links to '%s', which doesn't exist" % target))
            elif not os.path.realpath(target_path).startswith(os.path.realpath(plugin_root) + os.sep):
                problems.append(("error", prel, "links to '%s', outside the plugin" % target))


def structure(plugin, published=False):
    problems = []
    if not os.path.isdir(plugin):
        return [("error", plugin, "is not a folder")]
    root = os.path.abspath(plugin)
    folder_name = os.path.basename(root.rstrip(os.sep))

    claude = load_json(os.path.join(root, ".claude-plugin", "plugin.json"), problems,
                       ".claude-plugin/plugin.json")
    codex = load_json(os.path.join(root, ".codex-plugin", "plugin.json"), problems,
                      ".codex-plugin/plugin.json")
    names = set()
    versions = set()
    for label, data in ((".claude-plugin/plugin.json", claude), (".codex-plugin/plugin.json", codex)):
        if data is None:
            continue
        check_name(data.get("name"), label, problems)
        names.add(data.get("name"))
        v = data.get("version")
        if not v:
            problems.append(("error", label, "has no version"))
        elif not re.match(r"^\d+\.\d+\.\d+", str(v)):
            problems.append(("error", label, "version '%s' should look like 0.1.0" % v))
        versions.add(v)
        if not data.get("description"):
            problems.append(("warning", label, "has no description"))
        author = data.get("author")
        if not (isinstance(author, dict) and author.get("name")):
            problems.append(("warning", label, "has no author name; app validators warn about it"))
        if data.get("dependencies"):
            problems.append(("error", label, "lists dependencies; a made plugin must work on its own"))
        if data.get("mcpServers") or data.get("hooks"):
            problems.append(("error", label, "bundles connectors or hooks, which made plugins leave out"))
    if len(names) > 1:
        problems.append(("error", "setup files", "the two setup files use different names: %s" % sorted(map(str, names))))
    if len(versions) > 1:
        problems.append(("error", "setup files", "the two setup files have different versions: %s" % sorted(map(str, versions))))
    if names and folder_name not in names:
        problems.append(("warning", "folder", "folder '%s' doesn't match the plugin name" % folder_name))
    if codex is not None:
        if codex.get("skills") not in ("./skills/", "./skills"):
            problems.append(("error", ".codex-plugin/plugin.json", "needs \"skills\": \"./skills/\""))
        iface = codex.get("interface")
        if not isinstance(iface, dict) or not iface.get("displayName"):
            problems.append(("error", ".codex-plugin/plugin.json", "needs an interface block with a displayName"))

    skills_root = os.path.join(root, "skills")
    skill_dirs = []
    if os.path.isdir(skills_root):
        skill_dirs = [os.path.join(skills_root, d) for d in sorted(os.listdir(skills_root))
                      if os.path.isdir(os.path.join(skills_root, d))]
    if not skill_dirs:
        problems.append(("error", "skills/", "holds no skill"))
    elif len(skill_dirs) > 3:
        problems.append(("warning", "skills/", "holds %d skills; one job usually needs one, three at most" % len(skill_dirs)))
    for d in skill_dirs:
        check_skill(d, root, problems)

    if os.path.exists(os.path.join(root, "bin")):
        problems.append(("error", "bin/", "a top-level bin folder stops the plugin installing on claude.ai and Cowork"))
    for extra in (".mcp.json", os.path.join("hooks", "hooks.json")):
        if os.path.exists(os.path.join(root, extra)):
            problems.append(("error", extra, "made plugins don't bundle connectors or hooks"))
    has_readme = os.path.isfile(os.path.join(root, "README.md"))
    has_license = any(os.path.isfile(os.path.join(root, n)) for n in ("LICENSE", "LICENSE.md", "LICENSE.txt"))
    if published:
        if not has_readme:
            problems.append(("error", "README.md", "a published plugin needs a README with install steps"))
        if not has_license:
            problems.append(("error", "LICENSE", "a published plugin needs a licence file"))
    else:
        if has_readme:
            problems.append(("warning", "README.md", "not needed unless the plugin is published or shared"))

    for dirpath, dirnames, filenames in os.walk(root):
        for n in list(dirnames) + filenames:
            full = os.path.join(dirpath, n)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                problems.append(("error", rel, "is a shortcut (symlink); copy the real file in"))
            elif n in JUNK_NAMES or n.endswith(JUNK_SUFFIXES) or (dirpath == root and n in ROOT_ONLY_JUNK):
                problems.append(("error", rel, "doesn't belong in what gets installed"))
            elif os.path.isfile(full) and os.path.getsize(full) > 1_000_000:
                problems.append(("warning", rel, "is over 1 MB"))
        dirnames[:] = [d for d in dirnames if d not in JUNK_NAMES]
    return problems


# ---------------------------------------------------------------- privacy

PRIVACY_PATTERNS = [
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("phone number", re.compile(r"(?<![\w.+])\+?\(?\d[\d\s().-]{8,}\d(?!\w|\.\d)")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("key or token", re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|sk-ant-[A-Za-z0-9_-]{10,}|gh[pousr]_[A-Za-z0-9]{20,}|"
                                r"github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|"
                                r"xox[abprs]-[A-Za-z0-9-]{10,}|hf_[A-Za-z0-9]{30,})\b")),
    ("password", re.compile(r"\b(password|passwd|pwd|passcode|api[_ -]?key|secret|token)\s*[:=]\s*\S{4,}", re.I)),
    ("home folder path", re.compile(r"(/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+)")),
    ("link with a key in it", re.compile(r"https?://\S*[?&](token|key|sig|signature|access_token|auth)=\S+", re.I)),
]
SAFE_EMAIL_RE = re.compile(r"@(example\.(com|org|net)|test\.com|email\.com|domain\.com)$|^(you|name|user|someone|client)@", re.I)
SAFE_PATH_RE = re.compile(r"^(/Users|/home|[A-Za-z]:\\Users)[/\\](you|name|user|username|yourname|me)$", re.I)


def privacy(plugin, names_file=None, cleared_file=None):
    root = os.path.abspath(plugin)
    if not os.path.isdir(root):
        return None, "'%s' is not a folder" % plugin
    names = []
    if names_file:
        try:
            names = [n.strip() for n in read_text(names_file).splitlines() if n.strip() and not n.startswith("#")]
        except OSError as e:
            return None, "can't read names file: %s" % e
    cleared = set()
    if cleared_file and os.path.exists(cleared_file):
        cleared = {ln.split()[0] for ln in read_text(cleared_file).splitlines() if ln.strip() and not ln.startswith("#")}
    patterns = list(PRIVACY_PATTERNS)
    for n in names:
        patterns.append(("name you listed", re.compile(r"(?<!\w)%s(?!\w)" % re.escape(n), re.I)))
    flags = []
    for path in walk_files(root):
        rel = os.path.relpath(path, root)
        if not path.lower().endswith(TEXT_SUFFIXES) and os.path.basename(path) not in ("LICENSE",):
            continue
        for ln, line in enumerate(read_text(path).splitlines(), start=1):
            for kind, rx in patterns:
                for m in rx.finditer(line):
                    found = m.group(0)
                    if kind == "email" and SAFE_EMAIL_RE.search(found):
                        continue
                    if kind == "home folder path" and SAFE_PATH_RE.match(found):
                        continue
                    if kind == "phone number":
                        digits = re.sub(r"\D", "", found)
                        if len(digits) < 10 or re.match(r"^\d{4}-\d{2}-\d{2}", found.strip()):
                            continue
                    fid = hashlib.sha1(("%s|%s|%s" % (rel, kind, found)).encode()).hexdigest()[:8]
                    flags.append({"id": fid, "file": rel, "line": ln, "kind": kind,
                                  "found": found if len(found) <= 80 else found[:77] + "...",
                                  "cleared": fid in cleared})
    return flags, None


# ---------------------------------------------------------------- sessions

READ_COMMANDS = {"cat", "sed", "head", "tail", "less", "more", "nl", "bat", "awk", "view", "type",
                 "get-content", "gc"}
PEEK_LINES = 20  # reading this many lines or fewer only peeks at the description


def expand_braces(word):
    """a/{b,c}/d -> [a/b/d, a/c/d], as a shell would."""
    m = re.search(r"\{([^{}]*,[^{}]*)\}", word)
    if not m:
        return [word]
    out = []
    for part in m.group(1).split(","):
        out += expand_braces(word[:m.start()] + part + word[m.end():])
    return out


def is_peek(words):
    """head -12 FILE, head -n 12 FILE or sed -n '1,12p' FILE read only the top of the file."""
    prog = os.path.basename(words[0]).lower()
    n = None
    for i, w in enumerate(words[1:], start=1):
        if prog == "head":
            if re.fullmatch(r"-\d+", w):
                n = int(w[1:])
            elif w in ("-n", "--lines") and i + 1 < len(words) and words[i + 1].isdigit():
                n = int(words[i + 1])
            elif re.fullmatch(r"-n\d+|--lines=\d+", w):
                n = int(re.sub(r"\D", "", w))
        elif prog == "sed":
            m = re.fullmatch(r"(\d+),(\d+)p", w)
            if m and int(m.group(1)) <= 1:
                n = int(m.group(2))
    return n is not None and n <= PEEK_LINES


def shell_words(command):
    """Splits a command into words, with ; | && || and & as words of their own even
    when they touch a word, as in 'pwd; cat SKILL.md'."""
    try:
        lex = shlex.shlex(command, posix=True, punctuation_chars=";&|")
        lex.whitespace_split = True
        return list(lex)
    except ValueError:
        return re.findall(r"[;&|]+|[^\s;&|]+", command)


def codex_read_skill(command, path_rx, depth=0):
    """True if a shell command reads the skill's SKILL.md beyond a short peek."""
    words = shell_words(command)
    # bash -lc '<inner command>' and the like: look inside.
    if depth < 3 and len(words) >= 3 and os.path.basename(words[0]) in ("bash", "sh", "zsh") \
            and words[1] in ("-c", "-lc", "-ic"):
        return codex_read_skill(words[2], path_rx, depth + 1)
    segment = []
    folder = ""  # where an earlier 'cd' in the same command moved to
    for w in words + [";"]:
        if w in ("|", "||", "&&", ";", "&"):
            if segment and segment[0] == "cd" and len(segment) > 1:
                folder = os.path.join(folder, segment[1])
            elif segment and os.path.basename(segment[0]).lower() in READ_COMMANDS and not is_peek(segment):
                if any(path_rx.search(x) or path_rx.search(os.path.join(folder, x))
                       for w2 in segment[1:] for x in expand_braces(w2)):
                    return True
            segment = []
        else:
            segment.append(w)
    return False


def skill_fired(transcript_text, skill, app):
    """True if a saved transcript shows the skill starting."""
    name_rx = re.compile(r"^(?:[\w.-]+:)?%s$" % re.escape(skill))
    path_rx = re.compile(r"skills/%s/SKILL\.md(?![\w.-])" % re.escape(skill))
    for raw in transcript_text.splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            ev = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if app == "claude":
            msg = ev.get("message") if isinstance(ev, dict) else None
            content = msg.get("content") if isinstance(msg, dict) else None
            if not isinstance(content, list):
                continue
            for item in content:
                if not isinstance(item, dict) or item.get("type") != "tool_use":
                    continue
                inp = item.get("input") or {}
                if item.get("name") == "Skill" and name_rx.match(str(inp.get("skill") or inp.get("name") or "")):
                    return True
                if item.get("name") == "Read" and path_rx.search(str(inp.get("file_path", ""))):
                    return True
        else:
            if not isinstance(ev, dict) or not str(ev.get("type", "")).startswith("item."):
                continue
            item = ev.get("item") or {}
            # Only the command itself counts, never its output: a search that prints
            # the skill's path has not opened the skill.
            if item.get("type") == "command_execution" and codex_read_skill(str(item.get("command", "")), path_rx):
                return True
    return False


def final_reply(transcript_text, app):
    reply = ""
    for raw in transcript_text.splitlines():
        try:
            ev = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        if app == "claude" and ev.get("type") == "result" and isinstance(ev.get("result"), str):
            reply = ev["result"]
        if app == "codex" and ev.get("type") == "item.completed":
            item = ev.get("item") or {}
            if item.get("type") == "agent_message" and isinstance(item.get("text"), str):
                reply = item["text"]
    return reply


def other_skills(transcript_text, skill, app):
    """Names of other skills a session opened, so the person can see what competed."""
    found = set()
    any_rx = re.compile(r"skills/([\w.-]+)/SKILL\.md(?![\w.-])")
    for raw in transcript_text.splitlines():
        try:
            ev = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        if app == "claude":
            msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
            for item in msg.get("content") or []:
                if isinstance(item, dict) and item.get("type") == "tool_use" and item.get("name") == "Skill":
                    inp = item.get("input") or {}
                    name = str(inp.get("skill") or inp.get("name") or "").split(":")[-1]
                    if name:
                        found.add(name)
        else:
            item = ev.get("item") or {}
            if item.get("type") == "command_execution":
                cmd = str(item.get("command", ""))
                for name in set(any_rx.findall(" ".join(expand_braces(cmd)))):
                    if codex_read_skill(cmd, re.compile(r"skills/%s/SKILL\.md(?![\w.-])" % re.escape(name))):
                        found.add(name)
    found.discard(skill)
    return sorted(found)


def could_not_run(result, app):
    """A session that ended in an error and left no reply never really ran."""
    return bool(result["error"]) and not final_reply(result["transcript"], app) \
        and not skill_fired(result["transcript"], "\x00", app)


def sandbox_hint(results):
    blocked = os.environ.get("CODEX_SANDBOX") or any(
        "Operation not permitted" in (r.get("error") or "") for r in results)
    if not blocked:
        return ""
    return ("These sessions look blocked by the app's own sandbox. Run the same command where new sessions "
            "can start: ask the person to approve running it outside the sandbox, or to paste it into a terminal.")


SCRIPT_RUNNERS = {".py": ("python3", "python"), ".sh": ("bash", "sh"), ".js": ("node",)}


def script_rules(plugin_copy):
    """One allow rule per script in the plugin copy, for each usual way to run it.
    A rule for a folder doesn't match the files inside it, so each file gets its own."""
    rules = []
    for skill in plugin_skill_dirs(plugin_copy):
        scripts = os.path.join(skill, "scripts")
        if not os.path.isdir(scripts):
            continue
        for path in walk_files(scripts):
            ext = os.path.splitext(path)[1]
            for runner in SCRIPT_RUNNERS.get(ext, ()):
                rules.append("Bash(%s %s:*)" % (runner, path))
            rules.append("Bash(%s:*)" % path)
    return rules


# Extra command-line settings passed to every test session, such as a model choice.
APP_ARGS = []

# Test sessions are walled off from the person's own setup: no memory, no
# connectors or MCP servers, no web, no other skills or plugins, and no files
# outside the session's own folder. Only the plugin under test is there, as it
# would be for anyone who installs it, so the count is about the plugin alone.
NO_WEB_TOOLS = ["WebSearch", "WebFetch"]
CLAUDE_TEST_SETTINGS = {
    "claudeMdExcludes": ["**/CLAUDE.md", "**/CLAUDE.local.md", "**/.claude/rules/**"],
    "autoMemoryEnabled": False,
    "disableAllHooks": True,
}
CODEX_FEATURES_OFF = ("apps", "memories", "chronicle", "plugins", "remote_plugin", "plugin_sharing",
                      "recommended_plugins", "browser_use", "browser_use_external", "in_app_browser",
                      "computer_use", "goals", "hooks")


def person_codex_home():
    return os.path.realpath(os.path.expanduser(os.environ.get("CODEX_HOME") or "~/.codex"))


def codex_model_lines(home):
    """The person's own model and reasoning settings, so tests run on what they use."""
    try:
        text = read_text(os.path.join(home, "config.toml"))
    except OSError:
        return []
    lines = []
    for line in text.splitlines():
        if line.lstrip().startswith("["):
            break
        if re.match(r"^(model|model_reasoning_effort|model_provider)\s*=", line):
            lines.append(line)
    return lines


def codex_test_home(tmp, skill_dirs, can_write):
    """A Codex home made for one test session: the person's sign-in, their model,
    the skills under test and nothing else of theirs."""
    home = os.path.join(tmp, "codex-home")
    os.makedirs(os.path.join(home, "skills"))
    real = person_codex_home()
    auth = os.path.join(real, "auth.json")
    if os.path.exists(auth):
        os.symlink(auth, os.path.join(home, "auth.json"))
    for d in skill_dirs:
        # Installed skills sit outside the person's folder, so these do too.
        shutil.copytree(d, os.path.join(home, "skills", os.path.basename(d)))
    lines = codex_model_lines(real) + [
        'web_search = "disabled"',
        'approval_policy = "never"',
        'default_permissions = "plugin-test"',
        "",
        "[features]",
    ] + ["%s = false" % f for f in CODEX_FEATURES_OFF] + [
        "",
        "[permissions.plugin-test.filesystem]",
        '":minimal" = "read"',
        "%s = \"read\"" % json.dumps(home),
        "",
        '[permissions.plugin-test.filesystem.":workspace_roots"]',
        '"." = "%s"' % ("write" if can_write else "read"),
        "",
        "[permissions.plugin-test.network]",
        "enabled = false",
    ]
    with open(os.path.join(home, "config.toml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return home


def claude_test_files(tmp):
    no_mcp = os.path.join(tmp, ".no-mcp.json")
    settings = os.path.join(tmp, ".test-settings.json")
    with open(no_mcp, "w", encoding="utf-8") as f:
        json.dump({"mcpServers": {}}, f)
    with open(settings, "w", encoding="utf-8") as f:
        json.dump(CLAUDE_TEST_SETTINGS, f)
    return no_mcp, settings


def session_command(app, prompt, plugin, with_plugin, max_turns, can_write=False, claude_files=None):
    """plugin is the copy inside the session's own folder. Sessions may read
    there; with can_write they may also write there and run the plugin's scripts."""
    if app == "claude":
        cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
               "--max-turns", str(max_turns), "--restricted", "--no-session-persistence", "--strict-mcp-config"]
        if claude_files:
            cmd += ["--mcp-config", claude_files[0], "--settings", claude_files[1]]
        if can_write:
            cmd += ["--permission-mode", "acceptEdits"]
        if with_plugin:
            # --add-dir lets the skill read its own examples and scripts there.
            cmd += ["--plugin-dir", plugin, "--add-dir", plugin]
        allowed = ["Read", "Glob", "Grep"]
        scripts = script_rules(plugin) if with_plugin and can_write else []
        if scripts:
            # --restricted removes Bash unless named; the rules below still allow only these scripts.
            cmd += ["--tools", "default"]
        cmd += APP_ARGS + ["--disallowedTools"] + NO_WEB_TOOLS + ["--allowedTools"] + allowed + scripts
        return cmd
    # The test home's own permission profile sets what the session may read and write.
    # --ephemeral keeps test sessions out of the person's Codex session history.
    return ["codex", "exec", "--json", "--skip-git-repo-check", "--ephemeral"] + APP_ARGS + [prompt]


def run_session(app, prompt, plugin, skill_dirs, with_plugin, timeout, max_turns, dry_run,
                inputs=(), can_write=False):
    """Runs one fresh session in a new folder holding copies of the inputs and,
    with the plugin, a copy of the plugin. The folder is deleted after."""
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="plugin-starter-test-"))
    # The session works in a subfolder. The plugin sits beside it, outside, as an
    # installed plugin sits outside the person's folder, so a session looking
    # around its own folder doesn't open the plugin by accident.
    workdir = os.path.join(tmp, "work")
    os.makedirs(workdir, exist_ok=True)
    try:
        for src in inputs:
            dest = os.path.join(workdir, os.path.basename(src.rstrip(os.sep)))
            if os.path.isdir(src):
                shutil.copytree(src, dest)
            else:
                shutil.copy2(src, dest)
        plugin_copy = plugin
        env = dict(os.environ)
        claude_files = None
        if app == "claude":
            claude_files = claude_test_files(tmp)
            if with_plugin:
                # A copy outside the session's folder can be read, and changed without touching the real plugin.
                plugin_copy = os.path.join(tmp, ".plugin-under-test", os.path.basename(plugin.rstrip(os.sep)))
                shutil.copytree(plugin, plugin_copy)
        else:
            env["CODEX_HOME"] = codex_test_home(tmp, skill_dirs if with_plugin else [], can_write)
        cmd = session_command(app, prompt, plugin_copy, with_plugin, max_turns, can_write, claude_files)
        if dry_run:
            return {"command": cmd, "transcript": "", "error": None}
        try:
            proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout, env=env)
            err = None if proc.returncode == 0 else ("exit %d: %s" % (proc.returncode, proc.stderr.strip()[-300:]))
            return {"command": cmd, "transcript": proc.stdout, "error": err}
        except subprocess.TimeoutExpired as e:
            out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            return {"command": cmd, "transcript": out, "error": "stopped after %d seconds" % timeout}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def load_asks(tests_dir):
    path = os.path.join(tests_dir, "asks.json")
    try:
        with open(path, encoding="utf-8") as f:
            asks = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return None, "can't read %s: %s" % (path, e)
    for key, n in (("should_start", 3), ("should_not_start", 3)):
        if not isinstance(asks.get(key), list) or len(asks[key]) != n:
            return None, "%s needs exactly %d entries in '%s'" % (path, n, key)
    if not asks.get("skill"):
        return None, "%s needs the skill's name in 'skill'" % path
    inputs = asks.get("inputs", [])
    if not isinstance(inputs, list):
        return None, "%s: 'inputs' must be a list of file paths" % path
    resolved = []
    for item in inputs:
        full = os.path.abspath(os.path.join(tests_dir, os.path.expanduser(str(item))))
        if not os.path.exists(full):
            return None, "%s: input '%s' doesn't exist" % (path, item)
        resolved.append(full)
    asks["_inputs"] = resolved
    return asks, None


def plugin_skill_dirs(plugin):
    skills_root = os.path.join(plugin, "skills")
    if not os.path.isdir(skills_root):
        return []
    return [os.path.join(skills_root, d) for d in sorted(os.listdir(skills_root))
            if os.path.isfile(os.path.join(skills_root, d, "SKILL.md"))]


def stamp():
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def need_app(app, dry_run):
    exe = "claude" if app == "claude" else "codex"
    if dry_run or shutil.which(exe):
        return None
    return "'%s' isn't on this computer's command line, so fresh sessions can't start from here" % exe


# ---------------------------------------------------------------- commands

def print_problems(problems):
    errors = [p for p in problems if p[0] == "error"]
    warnings = [p for p in problems if p[0] == "warning"]
    for kind, where, what in errors + warnings:
        print("%s  %s: %s" % ("ERROR  " if kind == "error" else "warning", where, what))
    print("\n%d error(s), %d warning(s). %s" % (len(errors), len(warnings),
                                                "Passed." if not errors else "Not passed."))
    return errors


def cmd_structure(a):
    problems = structure(a.plugin, a.published)
    if a.json:
        print(json.dumps([{"level": k, "where": w, "problem": p} for k, w, p in problems], indent=2))
        return 1 if any(p[0] == "error" for p in problems) else 0
    return 1 if print_problems(problems) else 0


def cmd_privacy(a):
    flags, err = privacy(a.plugin, a.names, a.cleared)
    if err:
        print(err, file=sys.stderr)
        return 2
    open_flags = [f for f in flags if not f["cleared"]]
    if a.json:
        print(json.dumps(flags, indent=2))
        return 1 if open_flags else 0
    for f in flags:
        print("%s  %s  %s:%d  %s: %s" % (f["id"], "cleared" if f["cleared"] else "TO CLEAR",
                                         f["file"], f["line"], f["kind"], f["found"]))
    print("\n%d flag(s), %d left to clear. %s" % (len(flags), len(open_flags),
                                                  "Passed." if not open_flags else "Not passed."))
    return 1 if open_flags else 0


def cmd_trigger(a):
    asks, err = load_asks(a.tests)
    if err:
        print(err, file=sys.stderr)
        return 2
    missing = need_app(a.app, a.dry_run)
    if missing:
        print(missing, file=sys.stderr)
        return 3
    plugin = os.path.abspath(a.plugin)
    skill_dirs = plugin_skill_dirs(plugin)
    out_dir = os.path.join(a.tests, "runs", "trigger-%s-%s" % (a.app, stamp()))
    if not a.dry_run:
        os.makedirs(out_dir)
    rows = []
    for kind, key in (("ask", "should_start"), ("near-miss", "should_not_start")):
        for i, prompt in enumerate(asks[key], start=1):
            r = run_session(a.app, prompt, plugin, skill_dirs, True, a.timeout, 4, a.dry_run,
                            inputs=asks["_inputs"])
            fired = skill_fired(r["transcript"], asks["skill"], a.app)
            if a.dry_run:
                print("would run: %s" % " ".join(r["command"]))
                continue
            with open(os.path.join(out_dir, "%s-%d.jsonl" % (kind, i)), "w", encoding="utf-8") as f:
                f.write(r["transcript"])
            failed = could_not_run(r, a.app)
            others = other_skills(r["transcript"], asks["skill"], a.app)
            rows.append({"kind": kind, "n": i, "prompt": prompt, "started": fired, "could_not_run": failed,
                         "other_skills_opened": others, "error": r["error"]})
            status = "COULD NOT RUN" if failed else ("STARTED" if fired else "not started")
            print("%-9s %d  %-13s %s%s%s" % (kind, i, status, prompt[:60],
                                             ("  (also opened: %s)" % ", ".join(others)) if others else "",
                                             ("  (%s)" % r["error"]) if r["error"] else ""))
    if a.dry_run:
        return 0
    hits = sum(1 for r in rows if r["kind"] == "ask" and r["started"])
    false_hits = sum(1 for r in rows if r["kind"] == "near-miss" and r["started"])
    errors = sum(1 for r in rows if r["error"])
    failed = sum(1 for r in rows if r["could_not_run"])
    passed = hits >= 2 and false_hits == 0 and failed == 0
    result = {"app": a.app, "skill": asks["skill"], "asks_started": hits, "near_misses_started": false_hits,
              "sessions_with_errors": errors, "sessions_that_could_not_run": failed, "passed": passed, "runs": rows}
    with open(os.path.join(out_dir, "results.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    if failed:
        print("\n%d of 6 session(s) could not run, so there is no result yet. Not passed." % failed)
        hint = sandbox_hint(rows)
        if hint:
            print(hint)
        print("Transcripts and results: %s" % out_dir)
        return 1
    print("\nStarted on %d of 3 asks and %d of 3 near-misses. %s" % (hits, false_hits,
                                                                    "Passed." if passed else "Not passed."))
    if any(r["other_skills_opened"] for r in rows):
        print("Other skills of the person's own setup also opened in some sessions. They compete with this one "
              "wherever it's installed, so count a near-miss only by whether this skill started.")
    if errors:
        print("%d session(s) ended with an error; read the transcripts in %s before trusting this result." % (errors, out_dir))
    print("Transcripts and results: %s" % out_dir)
    return 0 if passed else 1


def cmd_compare(a):
    asks, err = load_asks(a.tests)
    if err:
        print(err, file=sys.stderr)
        return 2
    if not asks.get("real_request"):
        print("asks.json needs the real request in 'real_request'", file=sys.stderr)
        return 2
    missing = need_app(a.app, a.dry_run)
    if missing:
        print(missing, file=sys.stderr)
        return 3
    plugin = os.path.abspath(a.plugin)
    skill_dirs = plugin_skill_dirs(plugin)
    out_dir = os.path.join(a.tests, "runs", "compare-%s-%s" % (a.app, stamp()))
    if not a.dry_run:
        os.makedirs(out_dir)
    broken = []
    for label, with_plugin in (("with", True), ("without", False)):
        r = run_session(a.app, asks["real_request"], plugin, skill_dirs, with_plugin, a.timeout, 15, a.dry_run,
                        inputs=asks["_inputs"], can_write=True)
        if a.dry_run:
            print("would run (%s plugin): %s" % (label, " ".join(r["command"])))
            continue
        with open(os.path.join(out_dir, "%s.jsonl" % label), "w", encoding="utf-8") as f:
            f.write(r["transcript"])
        reply = final_reply(r["transcript"], a.app)
        with open(os.path.join(out_dir, "%s.md" % label), "w", encoding="utf-8") as f:
            f.write(reply)
        if could_not_run(r, a.app):
            broken.append(r)
            print("%s plugin: the session COULD NOT RUN  (%s)" % (label.capitalize(), r["error"]))
            continue
        note = ""
        if label == "with":
            note = " (the skill %s)" % ("started" if skill_fired(r["transcript"], asks["skill"], a.app) else "did NOT start")
        print("%s plugin: saved %s.md, %d characters%s%s" % (label.capitalize(), label, len(reply), note,
                                                             ("  (%s)" % r["error"]) if r["error"] else ""))
    if broken:
        print("No comparison yet: %d session(s) could not run." % len(broken))
        hint = sandbox_hint(broken)
        if hint:
            print(hint)
        print("Transcripts: %s" % out_dir)
        return 1
    if not a.dry_run:
        print("Both replies: %s. The person judges which is better." % out_dir)
    return 0


def cmd_fired(a):
    try:
        text = read_text(a.transcript)
    except OSError as e:
        print(e, file=sys.stderr)
        return 2
    fired = skill_fired(text, a.skill, a.app)
    print("started" if fired else "not started")
    return 0 if fired else 1


def main(argv=None):
    p = argparse.ArgumentParser(description="Plugin Starter's checker for the plugins it makes.")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("structure", help="check layout, setup files and skills")
    s.add_argument("plugin")
    s.add_argument("--published", action="store_true", help="the plugin will be published or shared")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_structure)

    s = sub.add_parser("privacy", help="flag private details for the person to clear")
    s.add_argument("plugin")
    s.add_argument("--names", help="text file of names to look for, one per line")
    s.add_argument("--cleared", help="text file of flag ids the person cleared, one per line")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_privacy)

    for name, func, helptext in (("trigger", cmd_trigger, "count whether the skill starts in fresh sessions"),
                                 ("compare", cmd_compare, "run the real request with and without the plugin")):
        s = sub.add_parser(name, help=helptext)
        s.add_argument("plugin")
        s.add_argument("--tests", required=True, help="tests folder holding asks.json")
        s.add_argument("--app", required=True, choices=("claude", "codex"))
        s.add_argument("--timeout", type=int, default=300, help="seconds per session (default 300)")
        s.add_argument("--dry-run", action="store_true", help="print the commands without starting sessions")
        s.add_argument("--app-arg", action="append", default=[], metavar="ARG",
                       help="extra setting for every test session, repeatable; for example "
                            "--app-arg=-m --app-arg=<model> to pick the model")
        s.set_defaults(func=func)

    s = sub.add_parser("fired", help="did a saved transcript show the skill starting?")
    s.add_argument("transcript")
    s.add_argument("--skill", required=True)
    s.add_argument("--app", required=True, choices=("claude", "codex"))
    s.set_defaults(func=cmd_fired)

    a = p.parse_args(argv)
    APP_ARGS[:] = getattr(a, "app_arg", [])
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
