# LangStage roadmap

What we plan to do next across the family (`langstage`, `-core`, `-cli`, `-jupyter`,
`-vscode`, `-hermes`, `-codraft`), ordered by how much each item helps someone new choose
LangStage and succeed with it. At most eight items. It starts from what a newcomer to
`langstage` meets first.

The daily sweep moves one item per run. Bugs and people's questions come before it. Ideas
come from the "Adoption notes" issue in each repo. Work on this site itself is in
[SITE_ROADMAP.md](SITE_ROADMAP.md).

## Next

1. **The README's first screen says why to pick LangStage** (`langstage`, then the other
   repos). Lead with what it does that the alternatives don't: an approval that is still
   there after a reload, and no front-end code. Install and the first agent come before the
   family table; the rename note moves down.
2. **`--demo` shows the product, not an echo** (`langstage`, `-cli`, `-jupyter`). A keyless
   demo with a tool call, live progress and an approval. In Codraft, the demo's own buttons
   propose an edit you can accept.
3. **Test every release with a plan, approvals and the default SQLite saver** (`-core`,
   `langstage`). That combination broke charts in 0.16.0, and only a real task found it.
4. **Answer each action in an approval separately on the web** (`langstage` #278), as VS Code
   does, with "Approve the rest" for a long batch.
5. **Say why not the obvious alternative, in each README**: `astream` or `ag-ui-langgraph`
   (`-core`), `langgraph dev` (`-cli`), Jupyter AI (`-jupyter`), ACP (`-vscode`), Hermes Agent
   (`-hermes`), Markdown with Quarto (`-codraft`). Short, tested, and fair about what the
   other one does better.
6. **A one-line Hermes**: `chat -q "…"`, one prompt in and one reply out, and resuming a
   session (`-hermes` #265).
7. **Tables line up in the terminal** (`-cli`). Query results print as raw `| a | b |` rows.
8. **Before you deploy** (`-core`): two `curl` commands that send a message and approve it,
   then durable checkpointers and task stores, disconnects and concurrent requests.

## Done

- **LangStage, Chainlit or Agent Chat UI?** (December 30, 2026): a comparison page from the
  same agent run on each, linked from "Which stage should I use?" and the LangSmith page.
