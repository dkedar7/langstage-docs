# Objectives & scope: the LangStage family, and this site

*What the family is for, what this repo is for, and how decisions get made. Each package's
own `OBJECTIVES.md` narrows this to that package. When triaging an issue, start there.*

## Family objective

Give any LangGraph agent a place people can use it, with no front-end code: the web, a
terminal, JupyterLab, VS Code or a document. The aim is adoption. Someone finds LangStage,
gets value within ten minutes, and goes on to use it for real work. Fixing bugs serves that;
it isn't the goal by itself.

| Package | Its job |
|---|---|
| [`langstage-core`](https://github.com/dkedar7/langstage-core/blob/main/OBJECTIVES.md) | Run any compiled graph the same way on every stage |
| [`langstage`](https://github.com/dkedar7/langstage/blob/main/OBJECTIVES.md) | A local web app around one workspace |
| [`langstage-cli`](https://github.com/dkedar7/langstage-cli/blob/main/OBJECTIVES.md) | A terminal client, interactive or scripted |
| [`langstage-jupyter`](https://github.com/dkedar7/langstage-jupyter/blob/main/OBJECTIVES.md) | An agent that works in your notebooks |
| [`langstage-vscode`](https://github.com/dkedar7/langstage-vscode/blob/main/OBJECTIVES.md) | A chat panel for your own agent in any VS Code-based editor |
| [`langstage-codraft`](https://github.com/dkedar7/langstage-codraft/blob/main/OBJECTIVES.md) | A document you and the agent write together |
| [`langstage-hermes`](https://github.com/dkedar7/langstage-hermes/blob/main/OBJECTIVES.md) | A ready-to-run agent with memory and skills |

## This site's objective

Get a newcomer from "which one do I want?" to a working agent, then answer the questions
that come up in real use.

- **In scope:** getting started, a page per stage, recipes, comparisons that are fair to the
  other tool, reference pages, and a gallery of real recordings.
- **Out of scope:** general LangGraph or LangChain teaching (link to their docs), internal
  design notes, and an entry for every small bug fix.
- Code on the site is tested against the latest releases wherever that works without a key.

## How decisions are made

1. **Order:** security, then correctness, then behavior that doesn't match what's advertised,
   then docs and ease of use, then polish, then new features.
2. **Direction:** the [roadmap](ROADMAP.md) says what comes next, by how much it helps someone
   new choose LangStage and succeed with it.
3. **Fix a shared cause once, in core,** instead of once per stage.
4. **Prefer the choice that is easy to undo.** Add a setting before changing a default. A
   breaking change needs a clear benefit, a changelog entry that says how to move, and a
   minor version bump.
5. **A new dependency has to earn its place.** Heavy ones go in an extra.
6. **Say no with a reason.** Not every request is worth building, and a clear answer beats an
   issue left open.
