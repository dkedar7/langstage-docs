---
title: What's new
description: New features and changed defaults in every LangStage package, newest first.
---

# What's new

The changes you'd notice, newest first. Bug fixes that don't change how you use a
stage aren't listed; every package's full changelog is in its repository.

<!-- Add an entry only for a new feature, command, tool, route or setting, or a changed
     default or behaviour users will notice. One or two lines, linking to the page. -->

## January 2027

### Week of January 1

- **A complete example for your own app.** An agent drafts payment reminders and waits for your
  answer on each one: one file, no API key.
  [Put an agent in your own app](core.md#put-an-agent-in-your-own-app)
- **Web 0.17.1 and VS Code:** an approval shows every value in the request. Names, ids and types
  were left out, so you could be asked to approve "delete_customer" without seeing which
  customer. The web has it now, VS Code from the next extension release.
- **An edit has to say what changed.** On a plain `interrupt()`, an `edit` without new values is
  refused, and the approval stays open. It used to run the original action. langstage-core 1.1.3.
- **Hermes 0.5.32:** Ctrl+C in `chat` stops the turn for good. Until now your next message picked
  it up again.
- **Terminal 0.6.76:** `git diff | langstage-cli -f - "write a commit message"` sends the piped
  text together with your message. [Scripting](stages/cli.md#scripting)
- **Codraft 0.12.19:** Word exports number each list on its own, and PowerPoint exports print list
  numbers.

## December 2026

### Week of December 28

- **Hermes 0.5.31:** one process can serve several people, each with their own memory,
  messages and skills. If your agent already talks to more than one person, read this:
  until now they shared one. [One home per person](stages/hermes.md#one-home-per-person)
- **Web 0.17.0:** an approval from your own `interrupt({"question": ..., "amount": ...})` shows
  the question and every value; it was a blank box.
  [How each surface presents a pause](guides/human-in-the-loop.md#how-each-surface-presents-a-pause)
- **Web 0.17.0:** a second `langstage run` in the same workspace exits with a message instead of
  running the first one's tasks and schedules again. Give each server its own `--workspace`.
  [Task board](stages/web.md)
- **Agents that work in parallel no longer mix their words.** Two branches or subagents
  answering at once came out as one scrambled message. Upgrade langstage-core to 1.1.2.
- **Codraft 0.12.18:** Word and PowerPoint exports print `[Company Name]` and signature lines as
  they are, without backslashes. [What you get](stages/codraft.md#what-you-get)
- **Reject holds however you send it.** `create_resume_input` and background tasks now give
  a plain `interrupt()` `False` for a reject, and an answer that can't be read is refused
  instead of counting as a yes. langstage-core 1.1.1.
  [Resuming from Python](guides/human-in-the-loop.md#resuming-from-python)
- **Charts and tables show in the web app for an agent with a plan and approvals.** They
  could go missing with the default SQLite history. Upgrade langstage-core to 1.1.1.
- **Hide a helper model's output.** A model call tagged `nostream` stays out of the reply.
  langstage-core 1.1.1. [Recipe](guides/recipes.md#hide-a-helper-model-call-from-the-reply)
- **JupyterLab 0.6.74:** set `LANGSTAGE_ASK_BEFORE_RUN=true` and the default agent asks before
  it runs or deletes a cell. No agent file needed.
  [Ask before running a cell](stages/jupyter.md#ask-before-running-a-cell)
- **JupyterLab 0.6.73:** the code on the approval card is the only code that can run.
  [Ask before running a cell](stages/jupyter.md#ask-before-running-a-cell)
- **Codraft 0.12.17:** importing a Word contract keeps its clause numbers (`4.1.1`, `(a)`),
  and a table row taller than a page continues on the next one.
  [Import a draft](stages/codraft.md#bring-in-a-document-you-already-have)
- **Reject now stops an agent that uses `if interrupt(...):`.** Your own `interrupt()` returns
  `True` for Approve and `False` for Reject on every surface. Before, Reject could run the
  action. If your graph reads `interrupt(...)["decisions"]`, it needs a one-line change.
  Web 0.16.0, Terminal 0.6.75, JupyterLab 0.6.72, VS Code sidecar 0.5.56, Hermes 0.5.30.
  [Ask from your own graph](guides/human-in-the-loop.md#ask-from-your-own-graph)
- **JupyterLab 0.6.72:** an approval to run a cell shows the cell's code, and asks again if
  the cell changed. [Ask before running a cell](stages/jupyter.md#ask-before-running-a-cell)
- **Hermes 0.5.30:** a paste in `chat` is one message, and a pasted `/` line is text, not a
  command. [Chat](stages/hermes.md#paste-and-multi-line-messages)
- **Terminal 0.6.74:** Ctrl+C stops the running turn and keeps the conversation, instead
  of quitting. At the prompt, press it twice to exit.
  [Interactive commands](stages/cli.md#interactive-commands)
- **JupyterLab 0.6.71:** open a tool call in the sidebar to see what the tool returned, or
  the error it raised. [In the sidebar](stages/jupyter.md#in-the-sidebar)
- **VS Code extension 0.6.14:** when one approval asks about several tool calls, approve
  one and reject another. [Human in the loop](guides/human-in-the-loop.md#how-each-surface-presents-a-pause)
- **Codraft 0.12.16:** exported PDFs have bookmarks from the headings and are tagged for
  screen readers. [What you get](stages/codraft.md#what-you-get)
- **A long tool can say what it is doing.** What your agent reports with LangGraph's
  `get_stream_writer()` shows while it works ("checked 12/30 packages").
  Web 0.15.0, Terminal 0.6.73, JupyterLab 0.6.70, VS Code extension 0.6.13.
  [Show progress from a long tool](guides/recipes.md#show-progress-from-a-long-tool)
- **Web 0.15.0:** an approval shows a script or an email as text with real line breaks,
  not escaped JSON, and **Edit** gives each argument its own box.
  [How each surface presents a pause](guides/human-in-the-loop.md#how-each-surface-presents-a-pause)
- **JupyterLab 0.6.69:** replies render tables, task lists and math.
  [The chat sidebar](stages/jupyter.md)
- **Web 0.14.11, Terminal 0.6.72, JupyterLab 0.6.70, VS Code extension 0.6.13:** when
  parallel branches each wait on an approval, you can answer every one of them, and the
  turn continues after the last.
  [Several approvals at once](guides/human-in-the-loop.md#several-approvals-at-once)
- **JupyterLab 0.6.68:** several notebook calls in one message run one at a time, in
  order. Before, cells were lost and the notebook file could be corrupted.
  [Notebook tools](stages/jupyter.md#notebook-tools-and-open-tabs)
- **JupyterLab 0.6.68:** `execute_cell` starts the kernel the notebook names, not always
  `python3`. [Notebook tools](stages/jupyter.md#notebook-tools-and-open-tabs)
- **Codraft 0.12.15:** a list item taller than a page continues on the next page, and a
  page break in a code listing always falls between two lines.
  [A Codraft export says blocks are cut off](getting-started/troubleshooting.md#a-codraft-export-says-blocks-are-cut-off)
- **langstage-core 1.0.81:** a stream you stop reading no longer blocks its thread for
  good. [Human in the loop](guides/human-in-the-loop.md#resuming-from-python)

### Week of December 21

- **langstage-core 1.0.80:** one turn at a time per thread. A double-clicked Approve no
  longer runs the approved step twice, and a second message waits for the first.
  [Human in the loop](guides/human-in-the-loop.md#resuming-from-python)
- **langstage-core 1.0.80:** `~/.deepagents/config.toml` is no longer read, because it is
  Deep Agents Code's own config. Copy any LangStage settings in it to
  `~/.langstage/config.toml`. [Migrating](migrating.md#config-vocabulary)
- **Hermes 0.5.28:** a loaded skill stays current: after the agent, the review or you
  change it, the next model call gets the new text. [Skills](stages/hermes.md#skills)
- **JupyterLab 0.6.67:** how to keep typing in a notebook while the agent edits it: install
  `jupyter-collaboration`. [Notebook tools](stages/jupyter.md#notebook-tools-and-open-tabs)
- **Web 0.14.10, VS Code extension 0.6.12:** the card of a call you approved with edits
  shows the arguments that ran, not the original ones.
  [How each surface presents a pause](guides/human-in-the-loop.md#how-each-surface-presents-a-pause)
- **Web 0.14.9:** **Edit** is on each action in an approval, and **Approve with edits**
  sends your edit; Approve never runs the original after an edit.
  [How each surface presents a pause](guides/human-in-the-loop.md#how-each-surface-presents-a-pause)
- **Terminal 0.6.71:** the approval card shows each argument in full (up to 1,000
  characters, then **Show full arguments**), and `-c` on a paused session asks its
  approval at once. [How each surface presents a pause](guides/human-in-the-loop.md#how-each-surface-presents-a-pause)
- **Hermes 0.5.27:** the agent can read and write a skill's `references/`, `templates/`,
  `scripts/` and `assets/` files. [Skills](stages/hermes.md#skills)
- **JupyterLab 0.6.66:** `execute_cell` reports a dead kernel (often out of memory)
  within seconds and says the variables were lost, instead of waiting out the timeout.
  [Notebook tools](stages/jupyter.md#notebook-tools-and-open-tabs)
- **VS Code sidecar 0.5.54, extension 0.6.11:** with a durable checkpointer, an
  approval pending when the editor reloads stays answerable.
  [Conversations and memory](stages/vscode.md#conversations-and-memory)
- **Codraft 0.12.14:** a code listing, block quote or callout taller than a page
  continues on the next page in PDF and HTML export, instead of losing its end.
  [A Codraft export says blocks are cut off](getting-started/troubleshooting.md#a-codraft-export-says-blocks-are-cut-off)
- **Web 0.14.7:** rich inline content now renders in the chat: the bundled
  `display_inline` tool, or any tool that returns its shape.
  [Bring your own agent](stages/web.md#bring-your-own-agent)
- **langstage-core 1.0.79:** parallel approvals can be answered, each by the
  `interrupt_id` on its frame, and a message sent during an approval is flagged
  `message_dropped`. [Human in the loop](guides/human-in-the-loop.md#several-approvals-at-once)
- **Hermes 0.5.26:** long sessions compress properly, `/compress` works,
  `compression.enabled`, `model.max_tokens` and `model.context_length` take effect, and
  nine settings that did nothing were removed. [Configuration](stages/hermes.md#configuration)
- **VS Code sidecar 0.5.52:** `SqliteSaver` and `PostgresSaver` work for memory that
  survives a reload. [Conversations and memory](stages/vscode.md#conversations-and-memory)
- **Codraft 0.12.13:** a failed save keeps your text in the open block (press Done to
  retry), and reloading or closing the tab with a block open asks first.
  [What you get](stages/codraft.md#what-you-get)

### Week of December 14

- **VS Code extension 0.6.8:** `langstage.agentSpec` takes `${workspaceFolder}`, `~`
  and the other variables `langstage.pythonPath` does, so a team can commit
  `"${workspaceFolder}/backend/agent.py:graph"`. [Configuration](stages/vscode.md#configuration)

### Week of December 7

- **Hermes 0.5.22:** with `memory.provider = "markdown"`, the agent searches your notes
  in `memories/notes/` with a new `memory_recall` tool. Before, it never saw them.
  [Look inside, offline](stages/hermes.md#look-inside-offline)
- **Hermes 0.5.20:** a cron job runs in the directory it was created in, so "summarize
  this repo every morning" reads the repo, not wherever the daemon started.
  `cron create --workdir` sets it. [Scheduled runs](stages/hermes.md#scheduled-runs-cron)
- **Terminal 0.6.66:** a pasted multi-line prompt is sent as one message, and a pasted
  `/reset` is just text. Type several lines in a `"""` block.
  [Interactive commands](stages/cli.md#interactive-commands)
- **langstage-core 1.0.74:** answering an approval twice, or after a restart, is an
  error (`nothing to resume …`) instead of a blank reply or an unprompted agent run.
  [Human in the loop](guides/human-in-the-loop.md)
- **Terminal 0.6.65:** links in a reply keep their URL, as `the docs (https://…)`.
  [Rendering](stages/cli.md#rendering)

## November 2026

### Week of November 30

- **Gallery:** [fix a failing test from the editor](gallery/invoice-rounding.md), in
  the VS Code panel. The agent runs the tests, traces a failure to how amounts are
  rounded, and edits the code once you approve. Recorded on a real model.
- **Codraft 0.12.10:** when the agent renames your document, the old title is kept in
  design history and the restyle notice says so; **Undo** brings it back.
  [Design history](stages/codraft.md#design-history-undo-a-restyle-010)
- **JupyterLab 0.6.62:** `langstage-jupyter --no-browser` prints the login URL once in a
  terminal, or a pointer to `jupyter server list` in a log.
  [Options](stages/jupyter.md)
- **langstage-core 1.0.72:** your own `interrupt({...})` with an `action_requests` key
  gets your answer unchanged; only a full `HumanInTheLoopMiddleware` request is checked
  in the decision verbs. [Human in the loop](guides/human-in-the-loop.md)
- **Terminal 0.6.64:** `--resume <id>` and `-c` work without `-a`: they use the agent
  the session was recorded with, so the `--list-sessions` hint runs as printed.
  [Sessions](stages/cli.md#sessions)
- **langstage-core 1.0.71:** tool cards show their arguments for models that send a
  whole tool call in one piece, such as Ollama through `langchain-ollama`. Before, the
  card showed only the tool's name. Upgrade `langstage-core` to get it on every stage.
- **Gallery:** [a weekly summary that remembers](gallery/weekly-summary.md), on
  Hermes. You explain once how you want the Monday sales summary; in a new session,
  "Monday summary, please." gets the same format. Recorded on a real model.
- **JupyterLab 0.6.61:** the agent is told which cell your cursor is in, and whether
  its last run failed, so "why did this cell fail?" works without counting cells or
  selecting text. [In the sidebar](stages/jupyter.md#in-the-sidebar)
- **Gallery:** [fix a failing notebook cell](gallery/notebook-fix.md) in JupyterLab.
  The agent traces a TypeError to how the data was loaded, fixes that cell once you
  approve, and reruns the notebook. Recorded on a real model.
- **JupyterLab 0.6.60, VS Code 0.5.49, Terminal 0.6.63:** agents on OpenAI-compatible
  models (OpenAI, OpenRouter, vLLM, Ollama) no longer fail with "Event loop is closed"
  on every other turn, or after **Approve** in JupyterLab.
  [Troubleshooting](getting-started/troubleshooting.md#the-second-turn-fails-with-event-loop-is-closed)

### Week of November 23

- **Documents 0.12.7:** exports are named after the title in any language,
  `rapport-d-activite-2026.pdf` or `日本の報告.pdf`, instead of dropping accents or
  falling back to `document.pdf`. [Export without a running server](stages/codraft.md#export-without-a-running-server)
- **Guide: [Test your agent in CI](guides/test-in-ci.md).** A GitHub Actions job that
  checks, with no API key, that your agent loads, runs a turn and still stops for
  approval on gated tools.
- **Hermes 0.5.14:** skills the agent writes stay in your Hermes home or project folder.
  A shared `skills.external_dirs` checkout is read-only to Hermes: it never writes,
  edits, pins or archives skills there. [Where skills live](stages/hermes.md#where-skills-live)
- **Hermes 0.5.16:** cron, `verify` and chat errors name an unset provider key, as
  `Connection error. (hint: ANTHROPIC_API_KEY is not set)`. [Scheduled runs](stages/hermes.md#scheduled-runs-cron)
- **Gallery:** a [board update](gallery/board-update.md) co-authored in Codraft, with
  suggestions, a comment-driven correction and a checkpoint, recorded on a real model.
- **Terminal 0.6.61:** approvals work in Git Bash / mintty, with a typed menu (a number
  or `a` / `r`) where the arrow-key menu can't run. [Interactive commands](stages/cli.md#interactive-commands)
- **Hermes 0.5.13:** `cron run-due` exits `1` when a job fails, so crontab, systemd
  or CI see the failure. [Scheduled runs](stages/hermes.md#scheduled-runs-cron)
- **Core 1.0.69 and web 0.14.3:** clearer first-run errors. A missing API key now
  names the variable to set instead of only saying "Connection error", and a busy port
  is one line from `langstage run`. [Troubleshooting](getting-started/troubleshooting.md)

### Week of November 16

- **Terminal 0.6.59:** each session records its agent, `--list-sessions` shows it, and
  `-c` continues the most recent session for the agent you're running, not another
  agent's. [Sessions](stages/cli.md#sessions)
- **Core 1.0.67:** retrying a failed or cancelled task, for example from a Board card,
  continues from where it stopped, so finished steps don't run twice and the prompt
  isn't repeated. [Task board](stages/web.md#task-board)
- **Terminal 0.6.57:** in the approval menu, a number moves the highlight to that
  option, and **Esc**, **q** or **Ctrl+D** leave it like **Ctrl+C**, with the turn still
  paused. [Interactive commands](stages/cli.md#interactive-commands)
- **Web 0.14.0:** type `@` in the chat to mention a workspace file, or use **Mention in
  chat** in the file browser. You can also drop a file on the chat to upload it and
  mention it. [Mention files in the chat](stages/web.md#mention-files-in-the-chat)
- **Codraft 0.12.0:** export a Word **redline**, either of the changes since a
  checkpoint or of the agent's pending suggestions. The changes are real tracked
  changes that reviewers accept or reject in Word. Since 0.12.1, a moved block shows as
  a Word move. [Redline Word export](stages/codraft.md#redline-word-export-012)
- **JupyterLab 0.6.56:** before each turn, the sidebar saves your open notebooks (since
  0.6.57, in every tab), so the agent sees the run you just did. Set
  `save_before_turn = false` to turn this off.
  [In the sidebar](stages/jupyter.md#in-the-sidebar)
- **Hermes 0.5.7:** `memory_enabled = false` and `user_profile_enabled = false` now keep
  MEMORY.md and USER.md out of the agent's prompt and memory. With both off, the agent
  has no `memory` tool. Since 0.5.9, `memory show` marks a layer that's off.
  [Turn a memory layer off](stages/hermes.md#turn-a-memory-layer-off)
- **Web 0.13.68:** one window reads a conversation at a time. Opening it in a second
  window or tab gives a read-only copy, and **Continue here** moves it.
  [History](stages/web.md#history)
- **Web 0.13.67:** **History** lists past conversations from the server. Reopen one to
  continue it, or delete it, from any browser and after a restart.
  [History](stages/web.md#history)
- **Web 0.13.66:** TeX renders as math in chat, the task view and Canvas, with `\( … \)`
  inline and `\[ … \]` or `$$ … $$` for display. A single `$` stays a dollar sign.
  [Highlights](stages/web.md#highlights)
- **Codraft 0.11.0:** name a checkpoint, see what changed since, and restore it. The
  agent can list checkpoints and read the changes too.
  [Checkpoints](stages/codraft.md#checkpoints-what-changed-since-and-going-back-011)
- **JupyterLab 0.6.55:** a new `read_cell_outputs` tool lets the agent read a cell's
  saved output and traceback without running it again.
  [Notebook tools](stages/jupyter.md#notebook-tools-and-open-tabs)
- **Hermes 0.5.4:** memory changes are recorded in the audit log. You can list them,
  diff them, and roll back a single entry.
  [See and undo memory changes](stages/hermes.md#see-and-undo-memory-changes)
- **Terminal 0.6.54:** a quiet or piped one-shot run prints the final tool result when
  the turn ends on one. It exits `1` when there's nothing to print.
  [Scripting](stages/cli.md#scripting)
