---
title: Hermes Agent on LangGraph
description: "An agent that saves what it learns as skills and keeps its own memory: Nous Research's Hermes Agent rebuilt on LangGraph and deepagents."
---

# Reference agent — `langstage-hermes`

Not a surface but an **agent**: the family's reference implementation, a faithful
reproduction of Nous Research's Hermes Agent on top of LangGraph and deepagents.
Drop it into any stage to see a rich, real-world agent at work.

[:material-github: dkedar7/langstage-hermes](https://github.com/dkedar7/langstage-hermes){ .md-button }
[:material-package: PyPI](https://pypi.org/project/langstage-hermes/){ .md-button }

## What it is

A deepagents-built agent with a **closed reflection → skill-creation loop**:

- After about 10 tool-using iterations, a review subagent writes or patches a
  `SKILL.md` capturing the pattern it just used, and adds it to a skill library.
- Next session, the agent sees the library's skill descriptions at startup and can
  `skill_view(name)` to load a skill's body on demand.
- A **curator** ages out skills that aren't used and archives stale ones.
- **Frozen-snapshot memory** (`MEMORY.md` and `USER.md`) keeps prompt-cache hits for
  the whole session, and **FTS5 session search** indexes every past conversation
  locally.

## Try it without a key

<!-- snippet: run -->
```bash
pip install langstage-hermes
langstage-hermes demo
```

`demo` runs the real reflection loop (the review subagent, `skill_manage`, the
skill library, the audit log and the FTS5 store) against a scripted model: no
network, no key. It prints the skill the loop wrote. The loop runs in a throwaway
home that is removed afterwards (`--keep-workspace` keeps it), so nothing lands in
your real skill library. If `HERMES_HOME` is set, only the demo session is copied
into `<HERMES_HOME>/state.db`, so `search` can find it.

!!! tip "If something goes wrong"
    [Troubleshooting](../getting-started/troubleshooting.md) covers [a missing API key](../getting-started/troubleshooting.md#no-api-key-it-may-say-connection-error), [notes the agent never uses](../getting-started/troubleshooting.md#hermes-never-uses-my-notes), [a setting that doesn't take effect](../getting-started/troubleshooting.md#a-setting-doesnt-take-effect), and more.

## Demo

<figure markdown="span">
  ![Animated demo: langstage-hermes demo closes the reflection-to-skill loop keyless, then search finds the session and skills list shows the library](../assets/demos/hermes.gif){ width="760" loading="lazy" }
  <figcaption><code>langstage-hermes demo</code>, then <code>search</code> and <code>skills list</code>, with <code>HERMES_HOME</code> in a temp directory. No API key.</figcaption>
</figure>

To see Hermes on a real model, the Gallery's
[weekly summary](../gallery/weekly-summary.md) has it save how you want a report in
one session and write the next one in a new session from a single line.

## Run it standalone

!!! warning "Needs a model key"
    `chat` and the live part of `verify` call the model. The default is
    `anthropic:claude-sonnet-4-6` with `ANTHROPIC_API_KEY`.

<!-- snippet: check -->
```bash
langstage-hermes doctor                 # Python, packages, keys, HERMES_HOME; keyless
langstage-hermes verify                 # offline checks, then one live round-trip
langstage-hermes chat                   # interactive REPL
langstage-hermes chat -a my_agent.py:graph   # chat with a different agent
```

`verify` runs its offline checks first (bundled prompts and skills, a writable
`HERMES_HOME`, the FTS5 store), so a keyless run still tells you the install is
sound. `verify --json` and `doctor --json` print a top-level `ok` plus a per-check
list, and `.ok` matches the exit code, so `langstage-hermes doctor --json | jq -e .ok`
is a one-line gate. Without a key, `verify --json` reports the live round-trip as
`skipped`, so a keyless CI check never makes a paid call. `doctor` checks that the
model's provider package is installed, for any provider LangChain knows (`ollama:`,
`google_genai:`, `groq:`...), and names the package to install. It does the same for
the auxiliary (reflection) model when it differs from the main one.

In `chat`: `/skills`, `/model <id>`, `/memory`, `/compress`, `/quit`.

### Paste and multi-line messages

A paste is one message with its line breaks, and a pasted line that starts with `/` is text,
not a command (since 0.5.30). To type several lines yourself, start with `"""` and end with
`"""`. Before 0.5.30, each pasted line went to the agent as its own request.

## Run it on any stage

It's a `CompiledGraph`, so any surface can run it:

<!-- snippet: run server -->
```bash
langstage-cli -a langstage_hermes.agent:graph           # terminal
langstage run --agent langstage_hermes.agent:graph      # web
langstage-jupyter -a langstage_hermes.agent:graph       # JupyterLab
langstage-agui --agent langstage_hermes.agent:graph     # AG-UI endpoint
```

## Add Hermes to an existing agent

Already have an agent? Keep your model, tools and system prompt, and add Hermes's
learning loop as middleware:

<!-- snippet: check -->
```python
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from langstage_hermes import hermes_middleware


@tool
def add_task(task: str) -> str:
    """Add a task to my to-do list."""
    return f"added: {task}"


model = init_chat_model("anthropic:claude-sonnet-4-6")
agent = create_agent(
    model,
    tools=[add_task],
    system_prompt="You are my personal assistant.",
    middleware=[*hermes_middleware(aux_model=model)],
    checkpointer=InMemorySaver(),
)
```

By default you get `reflection` (a review subagent saves what worked as skills and
memory), `skills`, `memory`, `recorder` (every turn searchable with
`session_search`) and `curator`.

- **More, or less.** `include=` adds `compression`, `todo`, `cronjob` (approval-gated,
  as above) or `budget`; `exclude=` drops a default.
- **Your prompt is kept.** Hermes appends its sections (tool guidance, your memory and
  user profile, the skills index) after your system prompt; it never replaces it.
- **No tool list to maintain.** Hermes's tools ride on the middleware, so
  `create_agent` binds them for you.
- **`aux_model`** runs the review subagent. Pass your own model to keep one provider
  and key.

!!! warning "One agent, one person"
    Everyone who talks to this agent shares its memory, recorded messages and skills, so
    what it learns about one person can reach the next. For an agent that serves several
    people, [give each one a home](#one-home-per-person).

It works with `deepagents.create_deep_agent` too (leave out `todo`, which deep agents
already have). For the whole Hermes agent, use `langstage_hermes.agent:graph` as above.

### One home per person

Hermes keeps everything in one folder, `HERMES_HOME`. To serve several people from one
process, build one agent per person, each with its own home (since 0.5.31):

<!-- snippet: check -->
```python
from functools import cache

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver

from langstage_hermes import HermesConfig, hermes_middleware

model = init_chat_model("anthropic:claude-sonnet-4-6")


@cache
def agent_for(user_id: str):  # your own id for a signed-in person, not text they typed
    config = HermesConfig.resolve(overrides={"hermes_home": f"homes/{user_id}"})
    return create_agent(
        model,
        system_prompt="You are Acme's support agent.",
        middleware=[*hermes_middleware(config, aux_model=model)],
        checkpointer=InMemorySaver(),
    )
```

A `session_id` separates conversations, not people. `cronjob` can't be used with a home set
this way, because scheduled jobs live in the shared `HERMES_HOME`. Before 0.5.31 the
`hermes_home` override was ignored, so upgrade before you rely on it.

## Look inside, offline

These read local state only: keyless, no model call. Each takes `--json`.

<!-- snippet: check -->
```bash
langstage-hermes search "profile slow python"                 # BM25 matches with highlighted snippets
langstage-hermes search --session <id> --around <msg> --window 5   # a window around one message
langstage-hermes search --browse --limit 20                   # recent sessions
langstage-hermes memory show                                  # USER.md + MEMORY.md, with size vs budget
langstage-hermes memory notes "rollback"                      # what MarkdownProvider would recall
langstage-hermes tools --implemented-only                     # the toolsets and their tools
```

- `search` understands FTS5 syntax: multi-word queries are AND, and `OR`, quoted
  phrases and prefix `wildcards*` work. Other punctuation just separates words, so
  `localhost:8080` or `what's slow?` work as typed. A query that still can't run is an
  error (exit 1), not "no match". `--json` snippets are plain text with
  `match_ranges` offsets.
- `memory show` prints each layer's size against its budget. An over-budget layer is
  still injected in full; the agent's `memory` tool just refuses new entries until
  it's trimmed.
- `memory notes` previews your long-form notes: Markdown files in
  `<HERMES_HOME>/memories/notes/`. Set `memory.provider = "markdown"` and the agent
  gets a `memory_recall` tool that runs the same search when a question calls for
  your notes (since 0.5.22). Without it, the preview ends with a note that the agent
  won't recall them, and `tools` lists `memory_recall` only when the agent gets it
  (0.5.24). A note that isn't UTF-8 is skipped with a warning.

### See and undo memory changes

The agent edits `USER.md` and `MEMORY.md` on its own, and both go into every later
session's prompt. Each change is recorded with the text it replaced, when it
happened, who made it (`agent`, or `review` for the review that runs after a turn)
and in which session.

<!-- snippet: check -->
```bash
langstage-hermes audit log --memory               # memory changes only (--skills: skills only)
langstage-hermes memory show --history            # the same list
langstage-hermes audit show <id>                  # the whole layer before and after one change
langstage-hermes audit rollback memory:user <id>  # undo one change (memory:memory for MEMORY.md)
```

- **A rollback undoes one change and keeps the rest.** The entry that change removed or
  replaced comes back, and the entry it wrote goes. Entries added later stay. With
  nothing changed since, the layer comes back exactly as it was, in the same order.
- **A layer never holds the same entry twice.** The `memory` tool's `add` skips text the
  layer already holds, and `replace` refuses to overwrite an entry with the text of
  another one; it tells the agent to `remove` the entry it no longer needs.
- **It refuses instead of guessing.** If the entry has been changed again since (by a
  later change, or by hand), or the result would exceed the layer's size budget,
  nothing is changed and the message names the change to undo first.
- **A rollback is itself recorded,** so it can be undone the same way. It reaches the
  agent's prompt from the next session on.
- **Hand edits are not recorded.** `audit log` notes when a layer on disk no longer
  matches its last recorded change, and `audit diff memory:user <id>` shows the
  difference.
- **Where the text lives.** The before and after text is stored in
  `<HERMES_HOME>/state.db`, next to your recorded conversations. Removing an entry
  from memory does not remove it from that log.

The [weekly summary](../gallery/weekly-summary.md) Gallery example ends on
`memory show --history` after a real session.

### Turn a memory layer off

To keep the agent from building a profile of you, set `user_profile_enabled = false`
under `[memory]` in `langstage-hermes.toml`. `USER.md` then stays out of the prompt,
and the `memory` tool no longer offers it; a call that names it anyway is refused.
`memory_enabled = false` does the same for `MEMORY.md`.

With one layer off, the agent's memory guidance and the review that runs after a turn
ask only for what the other layer keeps. With the profile off, they are told not to
save personal facts about you in `MEMORY.md` instead. With both off, the agent and its
review get no `memory` tool at all, and `langstage-hermes tools` marks the toolset ✗.
Files already on disk are left as they are. `memory show` and `/memory` still print an
off layer's file, marked `OFF` with the setting that turned it off, and
`memory show --json` reports `"enabled": false` for it.

## Skills

<!-- snippet: check -->
```bash
langstage-hermes skills list                  # bundled + user skills (--json)
langstage-hermes skills show <name>
langstage-hermes skills validate ./my-skill   # check a SKILL.md without installing; exit 0/1
langstage-hermes skills install ./my-skill    # install a skill directory
langstage-hermes skills audit                 # validate every installed skill
langstage-hermes skills remove <name>         # archive it; prints the exact rollback command
```

**What `install` copies.** Installing a **file** (`SKILL.md`, or a draft with another
name) copies only that file. Installing a **directory** copies the skill's contents
but never hidden entries (`.git`, `.env*`, `.venv`), symlinks, `node_modules`,
`__pycache__`, virtualenvs, `*.egg-info` or compiled Python files, and lists what it
skipped. So pointing it at a messy working directory can't leak secrets into the
agent's context. To ship support files (`references/`, `templates/`, `scripts/`),
install the directory. The agent sees them listed by `skill_view(name)` and reads one
with `skill_view(name, file_path="references/template.md")`;
`skill_manage(action="write_file", file_path=..., body=...)` writes one, never
`SKILL.md` (0.5.27).

A skill the agent has loaded stays in its system prompt for the session, with the file's
current text: a patch by the agent, the review or you shows on the next model call, and a
deleted skill drops out (0.5.28).

A skill needs a `description` and a non-empty body. `validate`, `install` and
`audit` reject one without, and the loader skips it with a warning rather than list
it to the model. Bundled skills can't be removed (hide one with
`skills.disabled` / `LANGSTAGE_HERMES_SKILLS_DISABLED`); when the agent edits a
bundled skill, it edits a copy in your skills directory.

### Where skills live

Hermes reads skills from four places. When two have a skill with the same name, the
later one wins:

1. the bundled skills that ship with Hermes
2. `<HERMES_HOME>/skills`, your own
3. `./.langstage-hermes/skills`, the project's, if that folder exists
4. each directory in `skills.external_dirs` (`LANGSTAGE_HERMES_SKILLS_EXTERNAL_DIRS`,
   comma-separated), for example a team's shared skills checkout

<!-- snippet: check -->
```toml
# langstage-hermes.toml
[skills]
external_dirs = ["~/src/team-skills"]
```

`skills install` puts a skill in `<HERMES_HOME>/skills`. A skill the agent writes, or
the review after a turn, goes to the project folder if it exists, else to
`<HERMES_HOME>/skills`. External dirs are
read-only to Hermes (since 0.5.14). The agent's `skill_manage`, `skills remove` and
`curator pin` refuse to change a skill there and name the directory, and the curator
never marks one stale or archives it. Change it in that checkout instead, or hide it
with `skills.disabled`.

**Plugins.** `langstage-hermes plugins list` shows the plugins discovered from all
four sources.

**Audit log.** Every skill change the agent or the CLI makes is recorded:
`langstage-hermes audit log`, `audit show <id> --diff`, `audit diff`, and
`audit rollback <name> <id>`. Each row names who made the change and the session
it happened in: `agent` for a skill saved during a turn, `review` for one the
review that runs after a turn wrote on its own, `cli` for a change you made from
the command line. Memory changes are in the same log (see
[See and undo memory changes](#see-and-undo-memory-changes)).

## Curator

The curator marks a skill `stale` after 30 days without use and archives it after
90 (`curator.stale_after_days` / `curator.archive_after_days`). "Use" means the agent actually loaded or edited the skill, not the file's
modification time. Pinned skills and bundled skills are never touched.

<!-- snippet: check -->
```bash
langstage-hermes curator status
langstage-hermes curator run            # a lifecycle pass now
langstage-hermes curator pin <name>     # never archive this one (unpin to undo)
langstage-hermes curator pause          # stop scheduled runs (resume to restart)
```

## Scheduled runs (cron)

<!-- snippet: check -->
```bash
langstage-hermes cron create --prompt "summarize today's notes" --schedule "0 18 * * MON-FRI"
langstage-hermes cron list
langstage-hermes cron run-due           # one tick: run every due job, then exit
langstage-hermes cron daemon            # run forever
```

- `--schedule` takes an interval (`30m`, `every 2h`), a standard cron expression
  (including `MON-FRI`, `JAN`, and `@daily` / `@hourly` / `@weekly`), or a one-shot
  `once at 2026-10-01T09:00`. A one-shot time in the past is refused.
- A job runs in the directory it was created in: the chat's workspace
  (`--workspace`, `[workspace] root`), else the current directory, wherever the daemon
  or `cron run-due` is started. Its file tools are rooted there. `cron create --workdir
  DIR` sets it, `cron list` shows it, and a run whose directory is gone fails with
  `workdir missing: …` (since 0.5.20). Jobs created earlier run in the daemon's
  directory, as before.
- `pause`, `resume` and `delete` manage jobs. A one-shot job whose run failed stays
  in the list, disabled, with its error.
- A failed run logs one line; set `LANGSTAGE_DEBUG=1` for the traceback. When the
  provider's key isn't set, the line says so:
  `Connection error. (hint: ANTHROPIC_API_KEY is not set)` (since 0.5.16). The daemon
  recovers from a lock file left by a crash.
- `cron run-due` exits `1` if any job in the tick failed, with
  `error: <n> of <m> cron job(s) failed: <ids>` on stderr, and `0` when every due job
  succeeded or nothing was due (since 0.5.13). So a crontab or systemd timer that runs
  it sees the failure. The daemon keeps running after a failed job.

### Letting the agent schedule jobs

The agent can't schedule jobs unless you turn on its `cronjob` tool (off by default):

<!-- snippet: check -->
```toml title="langstage-hermes.toml"
[cron]
agent_tool = true   # or LANGSTAGE_HERMES_CRON_AGENT_TOOL=true
```

With it on, a chat request like "summarize this repo every morning at 9" can create
the job itself.

- `list`, `show`, `pause` and `delete` run straight away.
- `create`, `resume` and `run-now` start or restart unattended runs, so they pause
  first and say what will be scheduled or run. Nothing happens until you approve.
  The web and terminal stages show Approve / Reject; `langstage-hermes chat` asks
  `approve? [y/N, or type a reason to reject]`, and `/yolo` approves automatically.
- A cron run's own agent never gets the tool, and
  `[agent] disabled_toolsets = ["cronjob"]` turns it off even with the flag on.

## Picking a model

Any `init_chat_model` string works, via `--model` or `model.default` in
`langstage-hermes.toml`. For OpenAI or OpenRouter:

<!-- snippet: check -->
```bash
pip install "langstage-hermes[openai]"
export OPENAI_API_KEY=sk-…            # or OPENROUTER_API_KEY=sk-or-v1-…
export OPENAI_BASE_URL=https://openrouter.ai/api/v1   # OpenRouter only
langstage-hermes chat --model openai:openai/gpt-4o-mini
```

Set `LANGSTAGE_HERMES_MODEL_AUX` too, so the reflection subagent uses the same
provider. Other extras: `[daytona]`, `[modal]` and `[ssh]` terminal backends.

## Configuration

- **Home.** Skills, memory, `state.db` and cron jobs live in the hermes home:
  `LANGSTAGE_HERMES_HOME`, else `HERMES_HOME`, else `~/.langstage-hermes`. An
  existing `~/.deepagent-hermes` from before the rename keeps being used.
- **Files.** `langstage-hermes.toml` (project) and `$HERMES_HOME/config.toml`
  (global) layer over the defaults, then `LANGSTAGE_HERMES_*` env vars, then CLI
  flags. Relative paths in a TOML file resolve against that file's directory.
- **Inspect.** `langstage-hermes --show-config` prints each value and its source;
  `--show-config --json` prints the same as JSON, with an `issues` list. A malformed
  file is reported as MALFORMED. Unknown keys in the hermes TOML files are listed in
  `toml.unknown_keys` and as `issues` with a `did_you_mean` hint, so
  `--show-config --json | jq -e '.toml.unknown_keys == []'` works as a CI config lint.
- **Context and length.** `compression.enabled = false` turns automatic compression
  off, `model.context_length` sets the window it compresses against (default
  200,000), and `model.max_tokens` caps each reply. Before 0.5.26 these three did
  nothing. Nine settings that never had an effect (the `[delegation]` keys,
  `agent.api_max_retries` and others) were removed; setting one prints a
  `has no effect` note.
- **Legacy names.** `deepagent-hermes.toml`, `DEEPAGENT_HERMES_*` and the
  `deepagent-hermes` command still work and print a one-line deprecation `note:`
  (silence with `LANGSTAGE_SUPPRESS_LEGACY_NOTICE=1`).

The full field list is in
[SPEC §2](https://github.com/dkedar7/langstage-hermes/blob/main/SPEC.md#2-configuration).
