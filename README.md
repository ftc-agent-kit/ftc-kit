# FTC Agent Kit

The FTC Agent Kit helps your coding agent work on your team's FIRST Tech Challenge robot code. Install it once on your own computer. The install puts nothing in your team's repo.

With the Kit, your agent:

- looks up the Competition Manual, FTC library docs and Part specs in the Kit's Corpus, at the library versions your repo uses, before it writes code
- follows the Practice Guide, a short set of Practices for FTC robot code, and offers at most one change after a task, which it makes only if you say yes
- reads Traces from the Tracer, a library your team can add that records each run on the robot
- writes confirmed facts about your robot, such as which way a motor turns, to `ROBOT.md` in your repo

## What you need

- One of the supported agents: Claude Code, Codex (the CLI or the desktop app) or Antigravity, on a Mac or on Windows.
- git. The install commands download the Kit with it.
- Android Studio. Your agent builds and installs the robot code with the Java and Android tools that come with it.
- A Google account.
- A place on a team. Your team's admin sends you a join link. If your team has no admin yet, you can create the team when you sign in.

## Install

Run the block for your agent in a terminal.

### Claude Code

```sh
claude plugin marketplace add ftc-agent-kit/ftc-kit
claude plugin install ftc-kit@ftc-agent-kit
```

Restart Claude Code after the install.

To check it worked, run `claude plugin list`. The list should show `ftc-kit@ftc-agent-kit` as enabled.

### Codex

On a Mac, the `codex` command may not be on your `PATH`. Use the full path to the CLI inside the ChatGPT desktop app:

```sh
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace add ftc-agent-kit/ftc-kit
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin add ftc-kit@ftc-agent-kit
```

If `codex` is on your `PATH`, the short form works too:

```sh
codex plugin marketplace add ftc-agent-kit/ftc-kit
codex plugin add ftc-kit@ftc-agent-kit
```

On Windows, the path to the CLI inside the desktop app is not known yet. Use `codex` if it is on your `PATH`.

To check it worked, run `codex plugin list`. The list should show `ftc-kit`. This has not been tried with the Kit.

The Codex extension for VS Code and other editors does not load plugins, so the Kit does not work there. Use the Codex desktop app or the Codex CLI.

### Antigravity

```sh
agy plugin install https://github.com/ftc-agent-kit/ftc-kit
```

To check it worked, run `agy plugin list`. The list should show `ftc-kit`. This has not been tried with the Kit.

## Sign in on first use

The first time your agent uses the Kit's Corpus, it asks you to sign in to the Kit's server with Google. No token is written to any file in your repo.

- If you are on a team, signing in with Google is all you need.
- If you are on no team yet, the sign-in page sends you to the team page on the Kit's website. Create a team there, or open your team's join link, then press **Finish connecting** within 15 minutes.

If the sign-in does not start on its own:

- In Claude Code, run `/mcp` and choose the server whose name ends in `ftc`.
- In Codex, run `codex mcp login ftc`. On a Mac, use the full path from the install block if `codex` is not on your `PATH`. This comes from Codex's docs and has not been tried with the Kit.
- In Antigravity, the `agy` command has no sign-in command for a server. Expect Antigravity to open the Google sign-in page in your browser the first time the agent uses the Kit. If it does not, run `agy plugin list` and check that `ftc-kit` is there and enabled. This has not been tried with the Kit.

## Update

When a newer version of the Kit is out, your agent tells you once in a session and gives you the command. It never runs the command for you.

### Claude Code

```sh
claude plugin marketplace update ftc-agent-kit
claude plugin update ftc-kit@ftc-agent-kit
```

Then restart Claude Code.

### Codex

```sh
codex plugin marketplace upgrade ftc-agent-kit
```

On a Mac, use the full path from the install block if `codex` is not on your `PATH`.

### Antigravity

Run the install line again:

```sh
agy plugin install https://github.com/ftc-agent-kit/ftc-kit
```

## Supported

| Agent | Mac | Windows |
| --- | --- | --- |
| Claude Code | yes | not yet tried |
| Codex CLI | yes | not yet tried |
| Codex desktop app | not yet tried | not yet tried |
| Antigravity | yes | not yet tried |
| Codex extension for VS Code and other editors | no | no |

The Kit has not yet been tried on Windows. The Codex desktop app has not been tried either.

## For Kit maintainers

The plugin sits at the root of this repo, in one layout that all three agents read:

```
.claude-plugin/plugin.json          Claude Code manifest
.claude-plugin/marketplace.json     Claude Code marketplace "ftc-agent-kit"
.codex-plugin/plugin.json           Codex manifest
.agents/plugins/marketplace.json    Codex marketplace "ftc-agent-kit"
.antigravity-plugin/plugin.json     Antigravity manifest
.mcp.json                           server "ftc" for Claude Code and Codex
mcp_config.json                     server "ftc" for Antigravity
skills/groundwork/                  the Groundwork
skills/practice-guide/              the Practice Guide index and its twelve Practices
skills/tracer/                      the Tracer skill file
skills/<skill>/                     the seven Skills: onboard, build, tune, debug, ask, review, upgrade
scripts/check.py                    the check below
```

Do not add a `plugin.json` at the root. It stops Codex loading the server.

Every change to the default branch raises the version. Change it in the three manifests and in the `Kit version` line of `skills/groundwork/SKILL.md`. Claude Code does not update a plugin whose version did not change.

Before you push, run the check. During development, while the deploy has not happened, run:

```sh
python3 scripts/check.py --allow-placeholder
```

Before a release, run it without the flag:

```sh
python3 scripts/check.py
```

Without the flag, the check fails on each text that waits for the deploy: the placeholder server URL, `https://SERVER-URL-NOT-SET.invalid/mcp`, in `.mcp.json` and `mcp_config.json`, the Reference Repo release "none yet" in the practice-guide skill, and Onboard's clone without `--branch`. With the flag, it lists each one and passes. Replace the server URL in both files at once.

The check also fails when:

- one of these is missing: the three manifests, the two marketplaces, `.mcp.json`, `mcp_config.json`, this README, the ten skill files, or a non-empty `LICENSE`
- a manifest's name is not `ftc-kit`, or the version in the three manifests and the Groundwork's `Kit version` line is not three dot-separated numbers or is not the same in all four
- a manifest or marketplace names a `./` path that does not exist, the Codex manifest lacks `"skills": "./skills/"` or `"mcpServers": "./.mcp.json"`, a marketplace is not named `ftc-agent-kit` or lists a plugin other than `ftc-kit`, or a `plugin.json` sits at the root
- `.mcp.json` lacks `"type": "http"`, a server config has no URL for the `ftc` server, a URL does not start with `https://` and end with `/mcp`, or the two URLs differ
- a folder under `skills/` is not a known skill, a skill's front matter name differs from its folder, or its description has fewer than 8 words or more than 1024 characters
- a Skill's first list item is not exactly the Groundwork step
- a skill file links to a file that does not exist, or names a skill that does not exist as "the `x` skill", "the x skill's" or "the x skill of `ftc-kit`"
- a quoted part name that starts with a capital, written as `Groundwork's "X"`, `the x skill's "X"`, `its "X" part`, `"X" part`, `"X" below`, `follow "X"`, `follow "X", then "Y"`, `steps ... of "X"` or `as in "X"`, is no heading outside code in the skill it names, or, when it names none, in the same file or a shared file
- "step N", "steps N and M" or "steps N to M" names a numbered step that the part does not have. The part is the one quoted after "of", or the part the pointer sits in.
- a branch named on a "Pick the branch" line is no heading in the same file
- a name starting `list_`, `search_`, `get_`, `fetch_`, `find_`, `query_` or `lookup_` appears in a skill's text, bare or alone in a code span, and is not `list_sources`, `search_corpus` or `get_entry`. Fenced code and longer code spans, such as `pose.get_heading()`, are not checked.
- the install commands (`plugin marketplace add`, `plugin install`, `plugin add`) in this README's Install part are not exactly the Kit's five
- the update commands here and in the Groundwork's "Kit updates" part differ, or either file names `ftc-kit@` with a marketplace other than `ftc-agent-kit`
- the sign-in commands in code spans (`/mcp` and the `claude`, `codex` and `agy` commands) here and in the Groundwork's "Signing in" part differ
- the skill files give the Tracer's Maven coordinate or its `includeGroup` in two ways, a Gradle line for the Tracer does not end `:v<three numbers>` or `:...`, or the tracer skill's "Offer and install" part has no line at the version in `check.py`
- the Practice Guide does not have twelve Practices, links each, and gives each its three headings and a `Reference Repo:` line

It also prints every pointer into the Reference Repo. To check those pointers against a local checkout of the Reference Repo, add `--reference-repo <path>`.

## Licence

The files in this repo are MIT licensed. See `LICENSE`. Each Source in the Corpus keeps its own licence, and the server reports it with each Entry.
