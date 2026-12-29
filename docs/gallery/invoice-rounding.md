---
title: "Example: agent that fixes a failing test in VS Code"
description: A LangGraph agent in VS Code traces a failing test to how Python rounds half a cent, and waits for approval on each edit. Code and data included.
image: assets/gallery/invoice-rounding.png
---

# Fix a failing test from the editor

<figure markdown="span">
  <video width="560" style="max-width:100%; height:auto" controls muted playsinline preload="metadata"
         poster="../../assets/gallery/invoice-rounding.png"
         aria-label="In the LangStage panel in VS Code, the developer asks why an invoice test fails. The agent runs the tests, lists and reads the code, and proposes two small edits to invoicing/totals.py, each waiting for approval. After both are approved it runs the tests again and explains that round() rounded $0.625 down; all three tests pass.">
    <source src="../../assets/gallery/invoice-rounding.webm" type="video/webm">
  </video>
  <figcaption>Claude Sonnet 5, unscripted, one take. Waits on the model play at 3x; the request, the approvals and the answer play at real speed.</figcaption>
</figure>

**Stage:** [VS Code](../stages/vscode.md), the LangStage panel. **Shows:** your own agent
working in the folder VS Code has open, tool cards for each step, an edit that waits for
**Approve** in the panel, and a test run that confirms the fix.

A test fails and the assertion says what came out, not why. Here the reason is one line
in a helper every total goes through: Python's `round()` rounds half to even, so $0.625
of tax becomes $0.62, and finance wants $0.63. This example is the loop of finding that
and fixing it, with the agent doing the reading and you approving each change.

## What happens

1. The repository is a small invoicing package for Northwind Outfitters. One of its
   three tests, `test_tax_rounds_half_up`, fails.
2. You ask the agent, Moss, in the panel: "One of the invoice tests fails. Can you find
   out why and fix it?" It runs the tests with `run_tests`, lists the files and reads
   `invoicing/totals.py`, where `to_cents` uses `round(amount, 2)` under a docstring
   that says amounts round half up.
3. It proposes two edits to `invoicing/totals.py`, each one an approval card with the
   old and new text: import `Decimal` and `ROUND_HALF_UP`, then round through
   `Decimal(...).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`.
4. You approve both. Moss runs the tests again, all three pass, and it says in three
   sentences what was wrong and what it changed.

## The agent

113 lines in [`gallery/invoice-rounding/agent.py`](https://github.com/dkedar7/langstage-docs/blob/main/gallery/invoice-rounding/agent.py).
The parts that matter:

- **Four small tools of your own.** `list_files`, `read_file`, `edit_file` and
  `run_tests`. They find the repository with `workspace_root()`, which in VS Code is
  the folder you have open (see the recipe
  [Point your file tools at the workspace](../guides/recipes.md#point-your-file-tools-at-the-workspace)).
- **Approval on edits, not on reads.** `HumanInTheLoopMiddleware` gates `edit_file`,
  with a short `description` that the approval card shows. Reading files and running
  the tests don't ask.
- **A system prompt that says how to fix:** run the tests first, fix the code rather
  than the test, make each edit only the lines that change so it is easy to review,
  and run the tests again afterwards.

<!-- snippet: skip -->
```python title="gallery/invoice-rounding/agent.py"
--8<-- "gallery/invoice-rounding/agent.py"
```

## Run it yourself

<!-- snippet: skip -->
```bash
git clone https://github.com/dkedar7/langstage-docs
cd langstage-docs/gallery/invoice-rounding
pip install langstage-vscode pytest langchain-anthropic
export ANTHROPIC_API_KEY=...
code workspace
```

Install the LangStage extension ([Install](../stages/vscode.md#install)), set
`langstage.agentSpec` to `../agent.py:graph` in the workspace's settings, open the
LangStage panel and ask "One of the invoice tests fails. Can you find out why and fix
it?" To use OpenRouter instead, set `OPENROUTER_API_KEY` and
`pip install langchain-openai`. The fix changes `invoicing/totals.py`, so
`git checkout workspace` puts the failing version back.

The data is fictional: Northwind Outfitters, the same shop as the
[board update](board-update.md) and the [notebook fix](notebook-fix.md).

## Related

- [VS Code](../stages/vscode.md): the stage, including
  [the LangStage panel](../stages/vscode.md#the-langstage-panel) and
  [its settings](../stages/vscode.md#configuration).
- [Human-in-the-loop](../guides/human-in-the-loop.md): approvals in every stage.
- [Fix a failing notebook cell](notebook-fix.md): the same loop in JupyterLab.

## About this recording

Recorded on 2026-12-06 with Claude Sonnet 5 (through OpenRouter), langstage-vscode
0.5.49 and langstage-core 1.0.72. The run is unscripted: the model chose every tool
call and wrote both edits and the answer. The recorder typed the request and clicked
**Approve**. Stretches where the screen is waiting on the model play at 3x. The take
cost about $0.03 in model calls.

The panel is recorded in the extension's webview harness, as the extension's own panel
demo is: the real panel and its host logic, talking to the real sidecar, without the
rest of the editor window around it. The recorder is
[`demos/gallery/record_invoice_rounding.py`](https://github.com/dkedar7/langstage-docs/blob/main/demos/gallery/record_invoice_rounding.py).
