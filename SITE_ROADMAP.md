# Site roadmap

A short backlog of improvements that make this site easier to use. The daily sweep
takes one item per run when the run isn't already heavy. Each item is one reviewable
PR, and it merges only with both checks green. Move an item to **Done** with its PR
number when it merges. Add ideas at the end of **Next**, and reorder the list when
priorities change.

Real-model recordings for the Gallery cost about $1 at most per sweep. Keys come only
through `op run`, and each Gallery page names the model it was recorded on. OpenRouter
has credit again (topped up by Nov 27). A Codraft take costs about $0.45, so plan on
two takes per sweep at most.

## Next

1. **Recipes, fifth batch.** Add answers as questions come up. A per-user workspace
   on the web app was considered for batch 3 and left out: no option gives each
   signed-in user their own folder (checked Dec 14: `LANGSTAGE_VIRTUAL_FS` gives each
   chat session an in-memory filesystem for the web app's built-in tools; it is per
   session, not per user). The MCP
   recipe's blocks are `skip` (verified by hand on Dec 30). They can't join the
   snippet tests yet: `langchain-mcp-adapters` needs `mcp<2` and `langstage-codraft` needs
   `mcp>=2`. When the adapters support version 2, update the recipe, drop its Codraft note
   and mark both blocks `check`.

## Dropped

- **Gallery index: a cost and time line on each card** (dropped Dec 8). Every entry
  is recorded on the same model, which the index intro already names, and only one
  page records a take cost, so the line would repeat itself or be blank on most cards.

## Done

- **Troubleshooting: an API key inside VS Code or JupyterLab**
  (`docs/getting-started/troubleshooting.md`, "No API key"): the editor's environment,
  not the terminal's, reaches the agent; start it from a shell with the key or call
  `load_dotenv()` in the agent file (VS Code gh #208).
- **Troubleshooting: a Codraft export says blocks are cut off**
  (`docs/getting-started/troubleshooting.md`): the three causes (a fixed box, a reserved
  area, a page with no room) and their fixes, `layout-check` and `export --strict` for CI;
  linked from the Codraft tip (Codraft 0.12.12).
- **Troubleshooting from every stage page**: a short "If something goes wrong" tip
  after each stage's Quickstart (and the Quickstart's step 3) linking the sections that
  stage hits most. No stage page linked Troubleshooting before.
- **Troubleshooting: Hermes never uses my notes**
  (`docs/getting-started/troubleshooting.md`): turn on `memory.provider = "markdown"`,
  then check with `memory notes` and `tools --toolset memory` (Hermes 0.5.24).
- **Exit codes: answer a pause from a later command** (`docs/reference/exit-codes.md`,
  "Tell a pause from a failure"): `-a … -c --no-interactive` after an exit `2`, as a run
  block (Terminal 0.6.69).
- **Troubleshooting: a VS Code agent spec with `${workspaceFolder}`**
  (`docs/getting-started/troubleshooting.md`, "The agent spec won't load"): the literal
  variable in the error, and the fix (VS Code extension 0.6.8).
- **Recipes, fifth batch: tools from an MCP server** (`docs/guides/recipes.md`):
  `MultiServerMCPClient` with a small FastMCP server. The blocks are `skip`; checked by
  hand with langchain-mcp-adapters 0.3.2 through the terminal, `langstage chat` and
  `langstage check --live`.
- **Troubleshooting: the terminal shows `…` and doesn't answer**
  (`docs/getting-started/troubleshooting.md`): an open `"""` block, how to close it, and
  the pasted-docstring fix (Terminal 0.6.68).
- **Troubleshooting: picking up a paused turn** (`docs/getting-started/troubleshooting.md`,
  "A run exits with code 2"): `langstage-cli -c` after leaving the approval menu (Terminal 0.6.67).
- **Recipes, fifth batch, first item** (`docs/guides/recipes.md`): give Hermes your
  team's runbooks with `memory.provider = "markdown"` and `memory_recall` (Hermes 0.5.22).
- **Recipes, fourth batch** (`docs/guides/recipes.md`): cap model and tool calls
  per turn with LangChain's limit middleware. The block runs keyless in CI.
- **Recipes, third batch** (`docs/guides/recipes.md`, PR #122): settings from a
  `[configurable]` table read in a tool through `RunnableConfig`, and per-conversation
  data keyed by `thread_id`. Both blocks run in CI.
- **Gallery: VS Code** (`docs/gallery/invoice-rounding.md`, PR #120): a failing
  invoice test traced to `round()` rounding half to even, two edits approved in the
  panel, and the tests rerun. Recorded in the extension's webview harness (the real
  panel, host logic and sidecar) with `demos/gallery/record_invoice_rounding.py`,
  which runs a Playwright spec from a langstage-vscode checkout. About $0.025 a take.
  Recording found that tool cards collapse to thin lines once the transcript
  overflows the panel's height; the clip uses a tall panel.
- **Gallery: Hermes** (`docs/gallery/weekly-summary.md`): a summary format saved to
  memory in one session and used from one line in the next, then
  `memory show --history`. Hermes as it ships, no agent code. Skills weren't shown:
  the review that writes them runs only after about ten tool calls or turns. Recording
  it found langstage-hermes #246 (the memory callout never shows in chat) and fixed
  `type_slowly` in the terminal recorder, which logged typed text only at the next
  read, so a typed line appeared all at once.
- **Gallery: JupyterLab** (`docs/gallery/notebook-fix.md`): a failing cell traced to
  how the CSV was loaded, the fix approved in the sidebar, and the notebook rerun.
  Linked from the JupyterLab page and "Which stage should I use?". Recording it found
  langstage-jupyter #215 (every turn after the first failed on OpenAI-compatible
  models), fixed in 0.6.60 before the take.
- **Recipes, second batch** (`docs/guides/recipes.md`): standing instructions with
  `system_prompt` (and how Hermes and Documents add theirs), file tools rooted at
  `workspace_root()`, and LangSmith tracing through its standard env vars.
- **Test your agent in CI** (`docs/guides/test-in-ci.md`, under Guides): a keyless
  GitHub Actions job (`check --json`, `--verify`, the exit-`2` approval gate, pytest
  with `verify()`) around a scripted model. Linked from Installation and Exit codes.
- **Gallery: Codraft** (`docs/gallery/board-update.md`): a board update drafted from the
  numbers, suggestions accepted, a comment-driven correction, and a checkpoint's
  changes. Linked from the Documents page and "Which stage should I use?".
- **Recipes** (`docs/guides/recipes.md`): any model through OpenRouter, an approval
  step, a scheduled prompt, the web app behind a proxy, serving to your own frontend.
- **Troubleshooting page** (`docs/getting-started/troubleshooting.md`): the first
  errors people hit, each with the real message and the fix, under Getting started.
- **Home: Codraft tab** (`demos/scripts/record_codraft.py`, keyless), so the home page
  now has a demo for every stage.
- **"Which stage should I use?"** (`docs/getting-started/choose-a-stage.md`), first in
  Getting started and linked from the home page.
- **Cross-links** between the stage pages and the Gallery.
- **Home: Hermes tab**, using the keyless demo CI already records.
- **What's new page** (`docs/whats-new.md`), with this file.
