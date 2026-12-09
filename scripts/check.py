#!/usr/bin/env python3
"""Check the ftc-kit plugin before a change lands on the default branch.

Run from anywhere: python3 scripts/check.py [--allow-placeholder] [--reference-repo PATH]

Exits 1 when any check fails. Needs only Python 3.8 or later.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PLUGIN_NAME = "ftc-kit"
MARKETPLACE_NAME = "ftc-agent-kit"
GITHUB_REPO = "ftc-agent-kit/ftc-kit"
SERVER_KEY = "ftc"
PLACEHOLDER_HOST = "SERVER-URL-NOT-SET.invalid"
TRACER_VERSION = "0.2.0"
TOOLS = {"list_sources", "search_corpus", "get_entry"}
DESCRIPTION_WORDS = 8
DESCRIPTION_LENGTH = 1024

MANIFESTS = [
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".antigravity-plugin/plugin.json",
]
MARKETPLACES = [
    ".claude-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
]
MANIFEST_PATH_KEYS = ["skills", "commands", "agents", "hooks", "mcpServers", "apps", "outputStyles", "lspServers"]
# Fields an agent needs to find the skills and the server. Codex finds neither without them.
REQUIRED_MANIFEST_FIELDS = {
    ".codex-plugin/plugin.json": {"skills": "./skills/", "mcpServers": "./.mcp.json"},
}
README = "README.md"
LICENSE = "LICENSE"
GROUNDWORK = "skills/groundwork/SKILL.md"
PRACTICE_INDEX = "skills/practice-guide/SKILL.md"
PRACTICES_DIR = "skills/practice-guide/practices"
SHARED_FILES = ["groundwork", "practice-guide", "tracer"]
SKILLS = ["onboard", "build", "tune", "debug", "ask", "review", "upgrade"]
FIRST_STEP = "1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply."
PRACTICE_HEADINGS = [
    "## Outcome",
    "## Why it matters on the robot",
    "## How to tell the repo already does it",
]
TRACER = "skills/tracer/SKILL.md"
INSTALL_COMMANDS = {
    f"claude plugin marketplace add {GITHUB_REPO}",
    f"claude plugin install {PLUGIN_NAME}@{MARKETPLACE_NAME}",
    f"codex plugin marketplace add {GITHUB_REPO}",
    f"codex plugin add {PLUGIN_NAME}@{MARKETPLACE_NAME}",
    f"agy plugin install https://github.com/{GITHUB_REPO}",
}
# Text that stays only until the Kit is deployed: (file, text, what to do at deploy).
DEPLOY_LEFTOVERS = [
    (".mcp.json", PLACEHOLDER_HOST, "put the deployed server's URL here and in mcp_config.json"),
    ("mcp_config.json", PLACEHOLDER_HOST, "put the deployed server's URL here and in .mcp.json"),
    (PRACTICE_INDEX, "none yet", "name the Reference Repo release the Kit goes with"),
    (PRACTICE_INDEX, "until a release is named", "read the named release, not the default branch"),
    ("skills/onboard/SKILL.md", "while no release is named", "clone with --branch <release> always"),
]

VERSION_LINE = re.compile(r"^Kit version: (\S+)$", re.MULTILINE)
VERSION_FORM = re.compile(r"^\d+\.\d+\.\d+$")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
# "the `x` skill", or without backticks only before "'s" or " of `ftc-kit`", so plain
# English such as "the right skill is Ask" is not read as a pointer.
SKILL_POINTER = re.compile(r"\bthe (?:`([a-z][a-z-]*)` skill\b|([a-z][a-z-]*) skill(?='s| of `ftc-kit`))")
TOOL_LIKE = re.compile(r"\b(?:list|search|get|fetch|find|query|lookup)_[a-z_]+\b")
CODE_SPAN = re.compile(r"`([^`]*)`")
POINTER = re.compile(r"^Reference Repo: `([^`]+)`$", re.MULTILINE)
LIST_ITEM = re.compile(r"^\s*(?:\d+\.|[-*]) ")
STEP_ITEM = re.compile(r"^(\d+)\. ")
HEADING_LINE = re.compile(r"^(#{1,6}) (.+)$")
AGENT_COMMAND = re.compile(r"^(?:\S*/)?((?:claude|codex|agy) .+)$", re.MULTILINE)
AGENT_COMMAND_SPAN = re.compile(r"`((?:claude|codex|agy) [^`]+)`")
INSTALL_LIKE = re.compile(r"^(?:claude|codex|agy) plugin (?:marketplace add|install|add)\b")
SIGN_IN_COMMAND = re.compile(r"`(/mcp|(?:claude|codex|agy) [^`]+)`")
PLUGIN_ID = re.compile(r"\bftc-kit@([A-Za-z0-9_-]+)")
TRACER_COORDINATE = re.compile(r"\bio\.github\.[A-Za-z0-9_.-]+:tracer\b")
TRACER_GRADLE = re.compile(r"\bimplementation '(io\.github\.[A-Za-z0-9_.-]+:tracer):([^']*)'")
TRACER_VERSION_FORM = re.compile(r"^\d+\.\d+\.\d+$")
INCLUDE_GROUP = re.compile(r"includeGroup '([^']+)'")
# A quoted part name. Group "skill" names the file whose headings must hold it.
# Without it, the heading must be in the same file or in a shared file.
# Headings are in sentence case, so a quoted word in lower case, such as "unknown", is no pointer.
PART = r"\"(?P<part>[A-Z][^\"]*)\""
PART_POINTERS = [
    re.compile(r"\b(?P<its>its) " + PART + " part"),
    re.compile(r"\b(?P<skill>Groundwork)'s " + PART),
    re.compile(r"\b(?P<skill>[a-z][a-z-]*)`? skill's " + PART),
    re.compile(PART + r" (?:part\b|below(?= says|[.,;]))"),
    re.compile(r"\b[Ff]ollows? " + PART),
    re.compile(r"\b[Ff]ollows? \"[^\"]+\", then " + PART),
    re.compile(r"\b(?:steps? [0-9a-z ,]+ of|as in) " + PART),
]
# "step 2", "steps 1 and 5", "steps 3 to 7", then optionally the part they are in. With no part,
# the steps are those of the part the pointer sits in.
STEP_POINTER = re.compile(
    r"\bsteps? (?P<nums>\d+(?:(?:,? and |, | to | or )\d+)*)"
    r"(?: of (?:the (?P<gw>Groundwork)'s |the `?(?P<skill>[a-z][a-z-]*)`? skill's |(?P<its>its ))?"
    + PART + ")?"
)
BRANCH_LINE = re.compile(r"Pick the branch: (.+)")
QUOTED = re.compile(r"\"([^\"]+)\"")

failures = []


def fail(message):
    if message not in failures:
        failures.append(message)


def read_text(rel):
    path = ROOT / rel
    if not path.is_file():
        fail(f"{rel}: file is missing")
        return None
    return path.read_text(encoding="utf-8")


def read_json(rel):
    text = read_text(rel)
    if text is None:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError as err:
        fail(f"{rel}: not valid JSON ({err})")
        return None


def skill_files():
    skills_dir = ROOT / "skills"
    return sorted(skills_dir.rglob("*.md")) if skills_dir.is_dir() else []


def rel_of(path):
    return path.relative_to(ROOT).as_posix()


def front_matter(text):
    """Return the key: value pairs of a SKILL.md front matter, or None.

    Reads plain, quoted and block (">", "|") values, the forms a skill's name and description take.
    """
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    pairs = {}
    key = None
    for line in text[4:end].splitlines():
        if line.startswith((" ", "\t")):
            if key is not None:
                pairs[key] = (pairs[key] + " " + line.strip()).strip()
            continue
        key, sep, value = line.partition(":")
        if not sep:
            key = None
            continue
        key, value = key.strip(), value.strip()
        if value[:1] in (">", "|"):
            value = ""
        elif len(value) > 1 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        pairs[key] = value
    return pairs


def body(text):
    """The text after the front matter."""
    end = text.find("\n---\n", 4) if text.startswith("---\n") else -1
    return text[end + 5:] if end >= 0 else text


def without_fences(text):
    """The text with every fenced code block blanked, so line numbers stay the same."""
    out = []
    in_fence = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            out.append("")
        else:
            out.append("" if in_fence else line)
    return "\n".join(out)


def parts_of(text):
    """Each heading outside code, with the numbers of the top-level steps before the next heading.

    Returns {heading: (start line, end line, step numbers)}, end being where the next heading of the
    same or a higher level starts.
    """
    lines = without_fences(body(text)).splitlines()
    heads = []
    for i, line in enumerate(lines):
        m = HEADING_LINE.match(line)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))
    parts = {}
    for n, (i, level, name) in enumerate(heads):
        end = next((j for j, lv, _ in heads[n + 1:] if lv <= level), len(lines))
        stop = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        steps = {int(m.group(1)) for m in map(STEP_ITEM.match, lines[i + 1:stop]) if m}
        parts.setdefault(name, (i, end, steps))
    return parts


def section(text, heading):
    """Return the lines under a '## ' heading, up to the next '## ' heading, or None."""
    lines = text.splitlines()
    if heading not in lines:
        return None
    start = lines.index(heading) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "\n".join(lines[start:end])


def first_list_item(text):
    in_fence = False
    for line in body(text).splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
        elif not in_fence and LIST_ITEM.match(line):
            return line
    return None


def check_path(rel, field, value):
    if isinstance(value, str) and value.startswith("./") and not (ROOT / value).exists():
        fail(f"{rel}: {field} names {value}, which does not exist")


def check_versions():
    """The version, three dot-separated numbers, is the same in the three manifests and the Groundwork."""
    found = {}
    for rel in MANIFESTS:
        data = read_json(rel)
        if data is None:
            continue
        if data.get("name") != PLUGIN_NAME:
            fail(f"{rel}: name is {data.get('name')!r}, expected {PLUGIN_NAME!r}")
        if "version" not in data:
            fail(f"{rel}: no version")
        else:
            found[rel] = data["version"]
        for key in MANIFEST_PATH_KEYS:
            values = data.get(key)
            for value in values if isinstance(values, list) else [values]:
                check_path(rel, key, value)
        for key, expected in REQUIRED_MANIFEST_FIELDS.get(rel, {}).items():
            if data.get(key) != expected:
                fail(f"{rel}: {key} is {data.get(key)!r}, expected {expected!r}")
    text = read_text(GROUNDWORK)
    if text is not None:
        lines = VERSION_LINE.findall(text)
        if len(lines) != 1:
            fail(f"{GROUNDWORK}: expected one 'Kit version: X' line, found {len(lines)}")
        else:
            found[GROUNDWORK] = lines[0]
    for rel, version in found.items():
        if not VERSION_FORM.match(str(version)):
            fail(f"{rel}: version {version!r} is not three dot-separated numbers, such as 0.1.0")
    if len(set(found.values())) > 1:
        listing = ", ".join(f"{rel} has {v}" for rel, v in found.items())
        fail(f"versions disagree: {listing}")
    return found


def check_marketplaces():
    for rel in MARKETPLACES:
        data = read_json(rel)
        if data is None:
            continue
        if data.get("name") != MARKETPLACE_NAME:
            fail(f"{rel}: name is {data.get('name')!r}, expected {MARKETPLACE_NAME!r}")
        plugins = data.get("plugins", [])
        names = [p.get("name") for p in plugins]
        if names != [PLUGIN_NAME]:
            fail(f"{rel}: plugins are {names}, expected [{PLUGIN_NAME!r}]")
        for plugin in plugins:
            source = plugin.get("source")
            if isinstance(source, dict):
                check_path(rel, "source.path", source.get("path"))
            else:
                check_path(rel, "source", source)
    if (ROOT / "plugin.json").exists():
        fail("plugin.json at the root stops Codex loading the server. Remove it.")


def check_server_url():
    mcp = read_json(".mcp.json")
    antigravity = read_json("mcp_config.json")
    if mcp is None or antigravity is None:
        return None
    server = mcp.get("mcpServers", {}).get(SERVER_KEY, {})
    a = server.get("url")
    b = antigravity.get("mcpServers", {}).get(SERVER_KEY, {}).get("serverUrl")
    if server.get("type") != "http":
        fail(f".mcp.json: mcpServers.{SERVER_KEY}.type is {server.get('type')!r}, expected 'http'")
    if not a:
        fail(f".mcp.json: no mcpServers.{SERVER_KEY}.url")
    if not b:
        fail(f"mcp_config.json: no mcpServers.{SERVER_KEY}.serverUrl")
    for rel, url in ((".mcp.json", a), ("mcp_config.json", b)):
        if url and not (url.startswith("https://") and url.endswith("/mcp")):
            fail(f"{rel}: server URL {url} must start with https:// and end with /mcp")
    if a and b and a != b:
        fail(f"server URLs differ: .mcp.json has {a}, mcp_config.json has {b}")
    return a


def check_skill_files():
    skills_dir = ROOT / "skills"
    if skills_dir.is_dir():
        for folder in sorted(p.name for p in skills_dir.iterdir() if p.is_dir()):
            if folder not in SHARED_FILES + SKILLS:
                fail(f"skills/{folder}: not a known Skill or shared file")
    for name in SHARED_FILES + SKILLS:
        rel = f"skills/{name}/SKILL.md"
        text = read_text(rel)
        if text is None:
            continue
        meta = front_matter(text)
        if meta is None:
            fail(f"{rel}: no front matter")
            continue
        if not meta.get("name"):
            fail(f"{rel}: front matter has no name")
        elif meta["name"] != name:
            fail(f"{rel}: name {meta['name']!r} differs from its folder {name!r}")
        check_description(rel, meta.get("description", ""))
        if name in SKILLS:
            check_first_step(rel, text)


def check_description(rel, description):
    words = len(description.split())
    if not description:
        fail(f"{rel}: front matter has no description")
    elif words < DESCRIPTION_WORDS or len(description) > DESCRIPTION_LENGTH:
        fail(
            f"{rel}: description has {words} words and {len(description)} characters. An agent picks "
            f"the skill by it, so give it at least {DESCRIPTION_WORDS} words and at most "
            f"{DESCRIPTION_LENGTH} characters."
        )


def check_first_step(rel, text):
    item = first_list_item(text)
    if item != FIRST_STEP:
        fail(f"{rel}: the first list item must be exactly {FIRST_STEP!r}, found {item!r}")


def check_links():
    for md in skill_files():
        rel = rel_of(md)
        text = md.read_text(encoding="utf-8")
        for target in MD_LINK.findall(text):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if not (md.parent / path).exists():
                fail(f"{rel}: links to {target}, which does not exist")


def check_skill_pointers():
    for md in skill_files():
        for name in {a or b for a, b in SKILL_POINTER.findall(md.read_text(encoding="utf-8"))}:
            if not (ROOT / "skills" / name / "SKILL.md").is_file():
                fail(f"{rel_of(md)}: names the {name} skill, which does not exist")


def parts_of_skill(skill):
    path = ROOT / "skills" / skill / "SKILL.md"
    return parts_of(path.read_text(encoding="utf-8")) if path.is_file() else None


def headings_of(skill):
    parts = parts_of_skill(skill)
    return None if parts is None else set(parts)


def check_part_pointers():
    for md in skill_files():
        rel = rel_of(md)
        text = without_fences(md.read_text(encoding="utf-8"))
        own = set(parts_of(text))
        nearby = set(own)
        for shared in SHARED_FILES:
            nearby |= headings_of(shared) or set()
        seen = set()
        for pattern in PART_POINTERS:
            for match in pattern.finditer(text):
                if match.start("part") in seen:
                    continue
                seen.add(match.start("part"))
                part = match.group("part")
                skill = match.groupdict().get("skill")
                if match.groupdict().get("its"):
                    skill = skill_before(text, match.start())
                if skill:
                    skill = skill.lower()
                    heads = headings_of(skill)
                    if heads is not None and part not in heads:
                        fail(f"{rel}: points at \"{part}\" in the {skill} skill, which has no such heading")
                elif part not in nearby:
                    fail(f"{rel}: points at \"{part}\", which is no heading here or in a shared file")
        for line in BRANCH_LINE.findall(text):
            for part in QUOTED.findall(line):
                if part not in own:
                    fail(f"{rel}: names the branch \"{part}\", which is no heading in this file")


def tool_names(text):
    """Tool-like names in prose: in plain text, or alone in a code span. A span that holds more,
    such as `pose.get_heading()`, and a fenced block are code examples."""
    prose = without_fences(text)
    names = set(TOOL_LIKE.findall(CODE_SPAN.sub(" ", prose)))
    for span in CODE_SPAN.findall(prose):
        if TOOL_LIKE.fullmatch(span):
            names.add(span)
    return names


def check_tool_names():
    for md in skill_files():
        for name in sorted(tool_names(md.read_text(encoding="utf-8")) - TOOLS):
            fail(f"{rel_of(md)}: names the tool {name}. The Kit's tools are {', '.join(sorted(TOOLS))}.")


def skill_before(text, pos):
    """The last skill named on the line before pos, which "its" refers to."""
    before = text[text.rfind("\n", 0, pos) + 1 : pos]
    named = [a or b for a, b in SKILL_POINTER.findall(before)]
    return named[-1] if named else None


def step_target(md, prose, match):
    """The (skill, parts, part) a step pointer names. With no part named, the part it sits in."""
    own = md.parent.name if md.name == "SKILL.md" else rel_of(md)
    own_parts = parts_of(prose)
    part = match.group("part")
    if part is None:
        line_no = prose.count("\n", 0, match.start())
        here = [(start, name) for name, (start, end, _) in own_parts.items() if start <= line_no < end]
        return own, own_parts, max(here)[1] if here else None
    skill = match.group("skill")
    if match.group("gw"):
        skill = "groundwork"
    elif match.group("its"):
        skill = skill_before(prose, match.start())
    if skill is None and part in own_parts:
        return own, own_parts, part
    for name in [skill] if skill else SHARED_FILES:
        parts = parts_of_skill(name)
        if parts and part in parts:
            return name, parts, part
    return None, {}, part


def check_step_pointers():
    for md in skill_files():
        prose = without_fences(body(md.read_text(encoding="utf-8")))
        for match in STEP_POINTER.finditer(prose):
            skill, parts, part = step_target(md, prose, match)
            if part not in parts:
                continue  # check_part_pointers reports a part that does not exist
            nums = [int(n) for n in re.findall(r"\d+", match.group("nums"))]
            if " to " in match.group("nums") and len(nums) == 2:
                nums = list(range(nums[0], nums[1] + 1))
            steps = parts[part][2]
            for n in nums:
                if n not in steps:
                    have = f"steps {min(steps)} to {max(steps)}" if steps else "no numbered steps"
                    fail(f"{rel_of(md)}: \"{match.group(0)}\" names step {n} of \"{part}\" in {skill}, which has {have}")


def check_update_commands():
    readme = read_text(README)
    groundwork = read_text(GROUNDWORK)
    if readme is None or groundwork is None:
        return
    readme_part = section(readme, "## Update")
    groundwork_part = section(groundwork, "## Kit updates")
    if readme_part is None:
        fail(f"{README}: no '## Update' section")
    if groundwork_part is None:
        fail(f"{GROUNDWORK}: no '## Kit updates' section")
    if readme_part is None or groundwork_part is None:
        return
    in_readme = set(AGENT_COMMAND.findall(readme_part))
    in_groundwork = set(AGENT_COMMAND_SPAN.findall(groundwork_part))
    if not in_readme or in_readme != in_groundwork:
        fail(
            f"update commands differ: {README} has {sorted(in_readme)}, "
            f"{GROUNDWORK} 'Kit updates' has {sorted(in_groundwork)}"
        )
    for rel, text in ((README, readme), (GROUNDWORK, groundwork)):
        for market in set(PLUGIN_ID.findall(text)) - {MARKETPLACE_NAME}:
            fail(f"{rel}: names ftc-kit@{market}, expected ftc-kit@{MARKETPLACE_NAME}")


def check_sign_in_commands():
    readme = read_text(README)
    groundwork = read_text(GROUNDWORK)
    if readme is None or groundwork is None:
        return
    readme_part = section(readme, "## Sign in on first use")
    groundwork_part = section(groundwork, "## Signing in")
    if readme_part is None:
        fail(f"{README}: no '## Sign in on first use' section")
    if groundwork_part is None:
        fail(f"{GROUNDWORK}: no '## Signing in' section")
    if readme_part is None or groundwork_part is None:
        return
    in_readme = set(SIGN_IN_COMMAND.findall(readme_part))
    in_groundwork = set(SIGN_IN_COMMAND.findall(groundwork_part))
    if not in_readme or in_readme != in_groundwork:
        fail(
            f"sign-in commands differ: {README} has {sorted(in_readme)}, "
            f"{GROUNDWORK} 'Signing in' has {sorted(in_groundwork)}"
        )


def check_install_commands():
    readme = read_text(README)
    part = section(readme, "## Install") if readme else None
    if part is None:
        fail(f"{README}: no '## Install' section")
        return
    found = {c for c in AGENT_COMMAND.findall(part) if INSTALL_LIKE.match(c)}
    for command in sorted(found - INSTALL_COMMANDS):
        fail(f"{README}: install command {command!r} is not one of the Kit's install commands")
    for command in sorted(INSTALL_COMMANDS - found):
        fail(f"{README}: the Install section lacks {command!r}")


def check_tracer_coordinate():
    found = {}
    groups = {}
    for md in skill_files():
        rel = rel_of(md)
        text = md.read_text(encoding="utf-8")
        for coordinate in TRACER_COORDINATE.findall(text):
            found.setdefault(coordinate, rel)
        for group in INCLUDE_GROUP.findall(text):
            groups.setdefault(group, rel)
    if not found:
        fail("skills/tracer/SKILL.md: states no Tracer coordinate io.github.<owner>:tracer")
        return
    if len(found) > 1:
        listing = ", ".join(f"{c} in {rel}" for c, rel in sorted(found.items()))
        fail(f"Tracer coordinates differ: {listing}")
        return
    tracer_group = next(iter(found)).rsplit(":", 1)[0]
    for group, rel in sorted(groups.items()):
        if group != tracer_group:
            fail(f"{rel}: includeGroup '{group}' differs from the Tracer's group {tracer_group}")


def check_tracer_version():
    """Every Gradle line for the Tracer gives a Maven Central version <x.y.z>, or ... where any version
    is meant. "Offer and install", where the agent finds the line to add, has one at TRACER_VERSION."""
    for md in skill_files():
        for coordinate, version in TRACER_GRADLE.findall(md.read_text(encoding="utf-8")):
            if version != "..." and not TRACER_VERSION_FORM.match(version):
                fail(f"{rel_of(md)}: Gradle line {coordinate}:{version} must end :<version>, such as :{TRACER_VERSION}")
    text = read_text(TRACER)
    install = section(text, "## Offer and install") if text else None
    if install is None:
        fail(f"{TRACER}: no '## Offer and install' section")
        return
    versions = [v for _, v in TRACER_GRADLE.findall(install)]
    if TRACER_VERSION not in versions:
        fail(f"{TRACER}: 'Offer and install' has no Tracer line at {TRACER_VERSION}, found {versions}")


def check_practices():
    index = read_text(PRACTICE_INDEX) or ""
    linked = set(MD_LINK.findall(index))
    pointers = []
    files = sorted((ROOT / PRACTICES_DIR).glob("*.md")) if (ROOT / PRACTICES_DIR).is_dir() else []
    if len(files) != 12:
        fail(f"{PRACTICES_DIR}: expected 12 Practices, found {len(files)}")
    for md in files:
        rel = rel_of(md)
        if f"practices/{md.name}" not in linked:
            fail(f"{PRACTICE_INDEX}: does not link {rel}")
        text = md.read_text(encoding="utf-8")
        for heading in PRACTICE_HEADINGS:
            if f"\n{heading}\n" not in text:
                fail(f"{rel}: no '{heading}' section")
        found = POINTER.findall(text)
        if not found:
            fail(f"{rel}: no 'Reference Repo:' pointer")
        pointers.extend((md.name, p) for p in found)
    return pointers


def deploy_leftovers():
    """Each (file:line, what to do) where text that waits for the deploy is still in place."""
    found = []
    for rel, needle, action in DEPLOY_LEFTOVERS:
        path = ROOT / rel
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if needle.lower() in line.lower():
                found.append((f"{rel}:{number}", f"has {needle!r}: {action}"))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--reference-repo",
        type=Path,
        help="a local checkout of the Reference Repo; each pointer must exist in it",
    )
    parser.add_argument(
        "--allow-placeholder",
        action="store_true",
        help="list text that waits for the deploy, such as the placeholder server URL, without failing",
    )
    args = parser.parse_args()

    versions = check_versions()
    licence = read_text(LICENSE)
    if licence is not None and not licence.strip():
        fail(f"{LICENSE}: file is empty")
    check_marketplaces()
    url = check_server_url()
    check_skill_files()
    check_links()
    check_skill_pointers()
    check_part_pointers()
    check_step_pointers()
    check_tool_names()
    check_update_commands()
    check_sign_in_commands()
    check_install_commands()
    check_tracer_coordinate()
    check_tracer_version()
    pointers = check_practices()
    leftovers = deploy_leftovers()

    missing_in_repo = []
    if args.reference_repo:
        for practice, path in pointers:
            if not (args.reference_repo / path).exists():
                missing_in_repo.append((practice, path))
        for practice, path in missing_in_repo:
            fail(f"{practice}: Reference Repo has no {path}")

    print(f"Version: {', '.join(sorted(set(versions.values()))) or 'none'}")
    if url:
        print(f"Server URL: {url}")
    print()
    print(f"Reference Repo pointers ({len(pointers)}):")
    for practice, path in pointers:
        mark = ""
        if args.reference_repo:
            mark = "  MISSING" if (practice, path) in missing_in_repo else "  ok"
        print(f"  {practice}: {path}{mark}")
    print()

    if args.allow_placeholder and leftovers:
        print(f"Waiting for the deploy ({len(leftovers)}), allowed by --allow-placeholder:")
        for where, what in leftovers:
            print(f"  {where} {what}")
        print()
    else:
        for where, what in leftovers:
            fail(f"{where} {what}. Before a release this must be gone. During development, add --allow-placeholder.")

    if failures:
        for message in failures:
            print(f"FAIL: {message}")
        print(f"\n{len(failures)} check(s) failed.")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
