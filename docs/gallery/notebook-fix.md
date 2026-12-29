---
title: "Example: agent that fixes a Jupyter notebook"
description: A LangGraph agent in JupyterLab traces a failed cell to how the data was loaded, proposes a fix, and waits for your approval. Code and data included.
image: assets/gallery/notebook-fix.png
---

# Fix a failing notebook cell

<figure markdown="span">
  <video width="1100" style="max-width:100%; height:auto" controls muted playsinline preload="metadata"
         poster="../../assets/gallery/notebook-fix.png"
         aria-label="In JupyterLab, a return-rate cell fails with a TypeError. Asked why, the agent in the sidebar reads the traceback and the CSV, proposes a change to the cell that loads the data, and waits for approval. After Approve, it reruns the notebook, and the table of return rates and the overall rate appear.">
    <source src="../../assets/gallery/notebook-fix.webm" type="video/webm">
  </video>
  <figcaption>Claude Sonnet 5, unscripted, one take. Waits on the model play at 3x; the error, the approval and the result play at real speed.</figcaption>
</figure>

**Stage:** [JupyterLab](../stages/jupyter.md), `langstage-jupyter`. **Shows:** your own
agent with the notebook tools, reading a failed cell's traceback without rerunning it,
a cell change that waits for your approval, and a rerun of the notebook.

A cell fails, and the traceback points at the line that broke rather than the reason.
Here the reason is two cells up: the warehouse export writes thousands with a comma,
so pandas loads one column as text and a division fails later. This example is the
loop of finding and fixing that, with the agent doing the reading.

## What happens

1. `returns.ipynb` loads Q3 returns by product from `returns.csv`. You run the load
   cell, then the return-rate cell, which fails with
   `TypeError: unsupported operand type(s) for /: 'int' and 'str'`.
2. You ask the agent, Wren, in the sidebar: "The return-rate cell fails. Can you find
   out why and fix it?" It finds the failed cell with `get_notebook_state`, reads
   its saved traceback with `read_cell_outputs` without running it again, reads the
   cells' source, and looks at the first lines of the CSV, where `units_sold` holds
   values such as `"1,840"`.
3. It fixes the cause rather than the cell that failed: it proposes changing the load
   cell to `pd.read_csv("returns.csv", thousands=",")`. The change waits in the sidebar
   with **Approve** and **Reject**.
4. You approve. Wren reruns the load cell and the two after it, and the notebook tab
   shows their new outputs: the return-rate table, with the Ridgeline 2P tent on top
   at 11.5%, and an overall Q3 return rate of 3.9%.

## The agent

77 lines in [`gallery/notebook-fix/agent.py`](https://github.com/dkedar7/langstage-docs/blob/main/gallery/notebook-fix/agent.py).
The parts that matter:

- **The notebook tools, plus one of your own.** `NOTEBOOK_TOOLS` from
  `langstage_jupyter.notebook_tools` read, edit and run cells in the kernel the
  notebook uses. `peek_file` shows the first lines of a data file. It finds the file
  with `workspace_root()`, so it reads the folder JupyterLab serves (see the recipe
  [Point your file tools at the workspace](../guides/recipes.md#point-your-file-tools-at-the-workspace)).
- **Approval on changes, not on reads.** `HumanInTheLoopMiddleware` gates
  `modify_cell` and `delete_cell`, each with a short `description` that the approval
  card shows. Reading cells and running them don't ask.
- **A system prompt that says how to debug:** read before changing anything, fix the
  cause and not the symptom, change as little as possible, then rerun the cells after
  the change and check them.

<!-- snippet: skip -->
```python title="gallery/notebook-fix/agent.py"
--8<-- "gallery/notebook-fix/agent.py"
```

## Run it yourself

<!-- snippet: check -->
```bash
git clone https://github.com/dkedar7/langstage-docs
cd langstage-docs/gallery/notebook-fix/workspace
pip install langstage-jupyter pandas langchain-anthropic
export ANTHROPIC_API_KEY=...
langstage-jupyter -a ../agent.py:graph
```

Open `returns.ipynb`, run the cells until one fails, and ask "The return-rate cell
fails. Can you find out why and fix it?" To use OpenRouter instead, set
`OPENROUTER_API_KEY` and `pip install langchain-openai`. The fix changes the notebook
file, so `git checkout returns.ipynb` puts the broken version back.

The data is fictional: Northwind Outfitters, the same shop as the
[board update](board-update.md), whose tent returns are this table's top row.

## Related

- [JupyterLab](../stages/jupyter.md): the stage, including
  [the notebook tools](../stages/jupyter.md#notebook-tools-and-open-tabs) and
  [using them from your own agent](../stages/jupyter.md#your-own-agent).
- [Human-in-the-loop](../guides/human-in-the-loop.md): approvals in every stage.
- [Board update](board-update.md): the same company's quarterly update, in Documents.

## About this recording

Recorded on 2026-11-30 with Claude Sonnet 5 (through OpenRouter), langstage-jupyter
0.6.60, langstage-core 1.0.70 and pandas 3.1. The run is unscripted: the model chose
every tool call and wrote the fix and the answer. The recorder ran the first two cells
and typed the request. Stretches where the screen is waiting on the model play at 3x.
The recorder is
[`demos/gallery/record_notebook_fix.py`](https://github.com/dkedar7/langstage-docs/blob/main/demos/gallery/record_notebook_fix.py).
