---
title: "Example: agent that remembers your format"
description: Tell the agent once how you like a weekly summary, and it uses that format in the next session. You can see and undo what it remembered.
image: assets/gallery/weekly-summary.png
---

# Weekly summary that remembers

<figure markdown="span">
  <video width="1036" style="max-width:100%; height:auto" controls muted playsinline preload="metadata"
         poster="../../assets/gallery/weekly-summary.png"
         aria-label="In the terminal, a shop owner tells Hermes how they want a weekly sales summary and asks it to remember. Hermes writes the week 47 summary and saves the format to memory. In a new chat session the owner only says 'Monday summary, please.' and Hermes writes the week 48 summary in the same format. memory show --history then lists the memory entry the agent added in the first session.">
    <source src="../../assets/gallery/weekly-summary.webm" type="video/webm">
  </video>
  <figcaption>Claude Sonnet 5, unscripted, one take, in a real terminal. Pauses are capped at 2.5 seconds; everything else plays at real speed.</figcaption>
</figure>

**Stage:** [Hermes](../stages/hermes.md), `langstage-hermes chat`. **Shows:** an
agent that saves what you tell it to its own memory, uses it in a later session
without being reminded, and a record of that change you can inspect and undo.

Most agents start every conversation from nothing, so you repeat the same
instructions each time. Hermes keeps two small memory files, `USER.md` and
`MEMORY.md`, writes to them itself, and puts them in the prompt of every later session.
This example is the smallest case of that: a format explained once and used the next
week.

## What happens

1. In the shop's folder you start `langstage-hermes chat` and explain the Monday
   summary you want: total revenue, then the top 3 products, then any product with
   returns over 5% of units sold, in whole dollars with no tables. You ask it to
   remember that, and to do week 47 now.
2. The agent lists `sales/`, reads `2026-W47.csv` and calls `memory` once, adding an
   entry to `USER.md`, the layer for what it knows about you. Then it answers in that
   format: $41,227 in total, the Cascade down jacket on top at $7,562, and the same
   jacket flagged for returns (3 of 38 units, 7.9%).
3. You quit and start a new `chat`, a fresh session with a new id and no
   conversation history. You type only "Monday summary, please."
4. The agent doesn't ask what you mean and doesn't look anything up in memory: the
   entry is already in its prompt. It lists `sales/`, reads both weekly files and
   reports the newer one, week 48, in the same shape: $85,340, the Ridgeline 2P tent
   on top at $15,936, and two products flagged (the tent at 7.8%, the Trailhead
   hiking boots at 7.4%).
5. Back at the shell, `langstage-hermes memory show --history` lists the change: one
   `add` to `memory:user`, made by the `agent`, in the first session's id.

## The setup

There's no agent code in this example. It runs Hermes itself, the family's reference
agent, with the file tools rooted at the folder you start it in and the memory and
session-search tools it always has. The folder holds two weekly CSVs and a
config that picks the model:

<!-- snippet: skip -->
```toml title="gallery/weekly-summary/workspace/langstage-hermes.toml"
--8<-- "gallery/weekly-summary/workspace/langstage-hermes.toml"
```

What makes the second session work:

- **The memory tool.** The agent decides what's worth keeping and calls `memory` with
  `add`, `replace` or `remove` on `USER.md` (about you) or `MEMORY.md` (about the
  work). Each layer has a size budget; `langstage-hermes memory show` prints both
  with their usage.
- **A frozen snapshot.** Each session starts with both files in its system prompt and
  keeps that copy unchanged until it ends, so the prompt stays cacheable. A note saved
  mid-session reaches the prompt from the next session on, which is why this example
  quits and starts again.
- **An audit log.** Every change is recorded with the text it replaced, who made it
  and in which session. `langstage-hermes audit rollback memory:user <id>` undoes one
  change; [See and undo memory changes](../stages/hermes.md#see-and-undo-memory-changes)
  has the details.

Hermes can also turn what worked into a skill, but that review runs after longer
sessions (about ten tool calls or ten turns), so it doesn't fire in this short
example. `langstage-hermes demo` shows that loop without a key.

## Run it yourself

<!-- snippet: check -->
```bash
git clone https://github.com/dkedar7/langstage-docs
cd langstage-docs/gallery/weekly-summary/workspace
pip install langstage-hermes
export ANTHROPIC_API_KEY=...
export HERMES_HOME=$(mktemp -d)     # a scratch home, so your own memory is untouched
langstage-hermes chat
```

To use OpenRouter instead, see the comments in `langstage-hermes.toml`. Leave out
`HERMES_HOME` to use your real Hermes home (`~/.langstage-hermes`), where the memory
carries over to every later chat.

The sales figures are fictional: eight products of an outdoor-gear shop over two
weeks, in
[`gallery/weekly-summary/workspace/sales/`](https://github.com/dkedar7/langstage-docs/tree/main/gallery/weekly-summary/workspace/sales).

## Related

- [Hermes](../stages/hermes.md): skills, the curator, scheduled runs and the full
  configuration.
- [See and undo memory changes](../stages/hermes.md#see-and-undo-memory-changes):
  `audit log`, `audit show` and `audit rollback`.
- [Incident investigator](incident-investigator.md): another terminal session, with
  your own agent and an approval menu.

## About this recording

Recorded on 2026-12-01 with Claude Sonnet 5 (through OpenRouter), langstage-hermes
0.5.16 and langstage-core 1.0.70, in a real terminal (a pseudo-terminal driven by
[`demos/gallery/record_weekly_summary.py`](https://github.com/dkedar7/langstage-docs/blob/main/demos/gallery/record_weekly_summary.py)),
with a fresh Hermes home. The run is unscripted: the model chose every tool call,
what to save to memory and how to word it. The recorder typed the two messages. The
session was saved as an
[asciinema cast](https://github.com/dkedar7/langstage-docs/blob/main/demos/gallery/weekly-summary.cast)
and played back in xterm.js to make the video. Pauses longer than 2.5 seconds are
capped; the typing, the output and the history play at real speed.
