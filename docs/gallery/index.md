---
title: LangGraph agent examples you can run
description: "Small LangGraph agents doing real work: support tickets, sales analysis, an incident, a notebook fix. Each has its code, its data and a recording."
---

# Gallery

Real agents doing real work, on the stage that suits each job. Every example is a small
LangGraph agent you can read in one sitting, with the data it works on, so you can run
it yourself and then swap in your own tools.

These aren't the keyless demos used elsewhere in the docs. Each one runs a real model,
Claude Sonnet 5, unscripted, recorded in one take. The only editing is that long waits
on the model are shortened; each page says by how much.

<div class="grid cards" markdown>

-   [![The Board fills with four ticket tasks; one waits in Review for a refund approval](../assets/gallery/support-triage.png)](support-triage.md)

    **[Support triage with approvals](support-triage.md)**

    Web app · Board · human-in-the-loop

    A support agent works four tickets in parallel and waits for a manager to approve
    a $189 refund.

-   [![A Canvas report on Q3 sales with Plotly charts, next to the agent's summary](../assets/gallery/sales-analyst.png)](sales-analyst.md)

    **[Sales analyst](sales-analyst.md)**

    Web app · Python · inline charts · Canvas

    An analyst agent answers "what drove Q3?" from a year of sales data, with charts
    and a written report.

-   [![A terminal session: the agent finds the cause of 503s and applies an approved config fix](../assets/gallery/incident-investigator.png)](incident-investigator.md)

    **[Incident investigator](incident-investigator.md)**

    Terminal · log search · approval menu

    An on-call agent traces a spike of 503s to a bad deploy, fixes the config once
    you approve, and writes the incident note.

-   [![A Codraft document with one paragraph changed since the "Sent to finance" checkpoint, shown as a word diff](../assets/gallery/board-update.png)](board-update.md)

    **[Board update with suggestions](board-update.md)**

    Documents · suggestions · checkpoints

    A co-author agent drafts a quarterly update from the numbers, then fixes the
    figure finance corrected, and a checkpoint shows what changed.

-   [![A JupyterLab notebook with a fixed return-rate table, next to the agent's explanation in the sidebar](../assets/gallery/notebook-fix.png)](notebook-fix.md)

    **[Fix a failing notebook cell](notebook-fix.md)**

    JupyterLab · notebook tools · approval

    A notebook co-pilot traces a TypeError to how the data was loaded, fixes that
    cell once you approve, and reruns the notebook.

-   [![The LangStage panel in VS Code: two approved edits to invoicing/totals.py, a passing test run and the agent's explanation](../assets/gallery/invoice-rounding.png)](invoice-rounding.md)

    **[Fix a failing test from the editor](invoice-rounding.md)**

    VS Code · LangStage panel · approval

    A repository agent traces a failing invoice test to how amounts are rounded,
    edits the code once you approve, and runs the tests again.

-   [![A terminal: Hermes writes the week 48 sales summary in the format it saved to memory a session earlier, then memory show --history lists that change](../assets/gallery/weekly-summary.png)](weekly-summary.md)

    **[Weekly summary that remembers](weekly-summary.md)**

    Hermes · memory · two sessions

    Hermes saves how you want a weekly summary, then writes next week's in a new
    session from just "Monday summary, please."

</div>

## What they have in common

- **Bring your own agent.** Each one is a plain `create_agent(...)` graph with a
  handful of tools. LangStage doesn't ask you to build it a special way; you point a
  stage at it with `--agent agent.py:graph`. The exception is the weekly summary,
  which runs Hermes, the family's ready-made agent, as it ships.
- **A human where it matters.** Refunds over $100 and production config changes pause
  with LangGraph's `interrupt()`. LangStage shows the request and the decisions it
  allows in whichever stage you're using: the web app's dialog or Board, the
  terminal's approval menu, the JupyterLab sidebar, or the VS Code panel. See [Human-in-the-loop](../guides/human-in-the-loop.md).
  In Codraft every change the agent makes to the document is a suggestion you accept.
- **Real files.** The agents read and write a workspace you can open: tickets and
  replies, a CSV and its charts, logs and an incident note, the numbers behind a
  board update, a notebook and the CSV it loads, a small Python repository, a shop's
  weekly sales.

The source for every example, and the scripts that recorded them, are in the docs
repository under
[`gallery/`](https://github.com/dkedar7/langstage-docs/tree/main/gallery) and
[`demos/gallery/`](https://github.com/dkedar7/langstage-docs/tree/main/demos/gallery).
