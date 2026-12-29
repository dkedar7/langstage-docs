---
title: "LangStage: a chat app for your LangGraph agent"
description: Give your LangGraph agent a web app, a terminal, a JupyterLab sidebar and a VS Code panel, with no front-end code. Open source, and it runs on your own machine.
---

# LangStage

**Every stage for your LangGraph agent.**

Write your agent once — any LangGraph `CompiledGraph`, from a single ReAct agent
to a **multi-agent supervisor** — and run it on every surface with the *same*
spec string, the *same* `langstage.toml` config, and the *same* `LANGSTAGE_*`
environment variables. The web, your terminal, JupyterLab, and VS Code all
become stages your agent can perform on.

<figure markdown="span">
  <video width="760" style="max-width:100%; height:auto" autoplay muted loop playsinline controls preload="metadata"
         poster="https://dkedar.com/media/langstage/langstage-cube-poster.jpg"
         aria-label="Animated overview: you define one LangGraph agent, and six LangStage faces assemble into a cube around it: a web app, a terminal, a notebook, an editor, an agent that learns, and your own app">
    <source src="https://dkedar.com/media/langstage/langstage-cube.mp4" type="video/mp4">
    <img src="https://dkedar.com/media/langstage/langstage-cube.gif" alt="Animated overview of the six LangStage stages built around one agent">
  </video>
  <figcaption>Define your agent once, then put it on every stage.</figcaption>
</figure>

=== "Web"

    <figure markdown="span">
      ![Animated demo: the web app streams a reply with a tool call, then runs a delegated task on the board](assets/demos/web.gif){ width="760" loading="lazy" }
    </figure>

=== "Terminal"

    <figure markdown="span">
      ![Animated demo: langstage-cli streams a tool call and reasoning, then asks for approval](assets/demos/cli.gif){ width="760" loading="lazy" }
    </figure>

=== "JupyterLab"

    <figure markdown="span">
      ![Animated demo: the JupyterLab sidebar runs a tool call and pauses for approval next to a notebook](assets/demos/jupyter.gif){ width="760" loading="lazy" }
    </figure>

=== "VS Code"

    <figure markdown="span">
      ![Animated demo: the LangStage panel in VS Code streams a tool call and reasoning, then resumes after Approve](assets/demos/vscode.gif){ width="440" loading="lazy" }
    </figure>

=== "Hermes"

    <figure markdown="span">
      ![Animated demo: langstage-hermes demo closes the reflection-to-skill loop keyless, then search finds the session and skills list shows the library](assets/demos/hermes.gif){ width="760" loading="lazy" }
    </figure>

=== "Documents"

    <figure markdown="span">
      ![Animated demo: in Codraft, the author asks for a shorter paragraph in a comment, accepts the co-author's suggested edit, then accepts a paragraph it drafted from chat](assets/demos/codraft.gif){ width="760" loading="lazy" }
    </figure>

One agent spec, six stages. The first four run the keyless demo agent
(`langstage_core.demo.tools:graph`). Hermes runs its own keyless demo, which turns a
session into a reusable skill, and Documents runs Codraft's keyless scripted
co-author, whose edits wait for you to accept them. All of them use the latest releases, and CI re-records
them when a release lands. To see real agents doing real work on a real model, a
support desk, a data analyst and an on-call investigator, visit the
[Gallery](gallery/index.md). For the latest features, see [What's new](whats-new.md).

!!! tip "Multi-agent? It already works."
    A supervisor, swarm, or crew compiles to the same `CompiledStateGraph`
    LangStage loads — so multi-agent routing and hand-offs run and stream exactly
    like a single agent, with no extra setup. See
    [Running a multi-agent supervisor](guides/multi-agent-supervisor.md).

## 30-second quickstart

No agent or API key yet? See a stage working with the built-in keyless demo
agent:

<!-- snippet: run server -->
```bash
pip install langstage
langstage run --demo
```

Then point it at *your* agent — a Python file (or module) that exports a
LangGraph `CompiledGraph`:

<!-- snippet: run server needs=my_agent.py -->
```bash
langstage run --agent my_agent.py:graph
```

That same `my_agent.py:graph` spec runs unchanged on every other stage below.

## The family

| Stage | Package | Try it |
|---|---|---|
| :material-web: Web app | [`langstage`](stages/web.md) | `langstage run --agent my_agent.py:graph` |
| :material-console: Terminal | [`langstage-cli`](stages/cli.md) | `langstage-cli -a my_agent.py:graph` |
| :material-notebook: JupyterLab | [`langstage-jupyter`](stages/jupyter.md) | `langstage-jupyter -a my_agent.py:graph`, then the chat sidebar |
| :material-microsoft-visual-studio-code: VS Code | [`langstage-vscode`](stages/vscode.md) | the LangStage panel (VS Code, Cursor, VSCodium, Windsurf, code-server), or `@langstage` in Copilot chat (sidecar from PyPI + the `.vsix` from the GitHub release) |
| :material-robot: Reference agent | [`langstage-hermes`](stages/hermes.md) | `langstage-hermes demo`, or `-a langstage_hermes.agent:graph` on any stage |
| :material-file-document-edit: Documents | [`langstage-codraft`](stages/codraft.md) | `langstage-codraft run --agent my_agent.py:graph`: co-author paged documents, approve the agent's suggestions, export PDF/PNG/HTML |
| :material-cog: Shared core | [`langstage-core`](core.md) | spec loading, layered config, the AG-UI bridge and the task engine behind every stage; `langstage-agui` serves any agent over AG-UI |

Not sure which one fits? [Which stage should I use?](getting-started/choose-a-stage.md)
maps each job to a stage and to an example of it working.

## Why LangStage

- **Write once, run anywhere.** A single `module:attr` / `path/to/file.py:attr`
  spec string is understood identically by every stage.
- **Keyless demos everywhere.** Every surface has a deterministic, keyless demo
  (`--demo` on most; `langstage-hermes demo`), and a tool demo
  (`langstage_core.demo.tools:graph`, or `--demo=tools`) shows tool calls, reasoning
  and an approval prompt without an API key.
- **One config story.** `defaults < ~/.langstage/config.toml < langstage.toml <
  LANGSTAGE_* env < flags`. Inspect the resolved values anywhere with
  `--show-config`, and gate CI on them with `langstage config --strict`.
- **Preflights and scripts.** Every surface can check an agent in one command
  (`--verify`, `check --live`, `--selfcheck`), run one turn and print the reply,
  and uses the same [exit codes](reference/exit-codes.md): `0` ok, `1` failed, `2`
  paused for a human, `64` usage error.
- **Human-in-the-loop on every stage.** One set of
  [decision verbs](guides/human-in-the-loop.md) (`approve`, `edit`, `reject`,
  `respond`), with approval buttons in the web app, JupyterLab and VS Code, and a
  menu in the terminal.
- **Built on the standard.** Pure [LangGraph](https://github.com/langchain-ai/langgraph);
  every surface streams through the official
  [AG-UI](https://github.com/ag-ui-protocol/ag-ui) adapter, and the same
  [frames](reference/frames.md) are available to your own code.

!!! tip "Coming from `deepagent-*` or `cowork-dash`?"
    Every package was renamed into the LangStage family. Your old `pip install`s,
    imports, and commands still work — see [Migrating](migrating.md).

Start with [Installation](getting-started/installation.md) →
