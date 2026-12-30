---
title: LangStage vs Chainlit and Agent Chat UI
description: "Choosing a chat UI for a LangGraph agent: what LangStage, Chainlit and LangChain's Agent Chat UI each needed to run the same agent, and when to pick each."
---

# LangStage, Chainlit or Agent Chat UI?

All three put a chat window on an agent. If you have a LangGraph graph and want people to
use it, these are the ones you'll compare. We ran the same small agents on each in December
2026; this is what we saw, including where the others are better.

**In short:** pick LangStage to run a graph you already have with no UI code, and to have
approvals that hold up. Pick Chainlit to build a custom chat app in Python. Pick Agent Chat
UI to own and change the front-end code.

## What we ran

| | **LangStage** | **Chainlit** | **Agent Chat UI** |
|---|---|---|---|
| Tested version | 0.14.6 and 0.14.9 | 2.12.0 | the `create-agent-chat-app` 0.1.6 template, with `langgraph dev` |
| To run our graph | One install, one command | About 30 lines of app code, including the approve and resume loop | Two servers and a `langgraph.json` |
| Installed size | About 104 MB | About 185 MB, with LangChain | 458 MB of npm packages for the web app |
| Approvals | Shown for a plain `interrupt()` | You write the buttons and the resume | Shown once we changed the graph to suit it |
| A pending approval after a page reload | Still there | Lost with the chat in the default setup (we didn't set up its data persistence) | Still there |
| Editing an approval's arguments | One text box per argument (since 0.15.0) | You build it | One text box per argument |
| Charts | Plotly shows inline | Plotly shows inline | Not tested |
| Editing a message you sent | Not yet | Not tested | Yes |
| Also included | File browser, task board, schedules, history | Building blocks for your own app | The front-end source, yours to change |

Versions move quickly, so check anything that decides it for you.

## Pick LangStage if you want to…

- **run the graph as it is.** `langstage run --agent my_agent.py:graph` needs no UI code.
- **trust the approval step.** A waiting approval is still there after a reload, and an
  edited argument is what runs. See [Human-in-the-loop](guides/human-in-the-loop.md).
- **leave work running.** The same agent runs on the [Board](stages/web.md) or a schedule,
  and stops for your approval there too.
- **use it in more than one place**: the web, a terminal, JupyterLab and VS Code, from the
  same file.

## Pick Chainlit if you want to…

- **design the chat yourself in Python**, with your own steps, elements and actions;
- use a framework other than LangGraph. LangStage only runs LangGraph graphs.

## Pick Agent Chat UI if you want to…

- **own the front end** and change it in React;
- talk to an agent already served by a LangGraph server.

If you want your own front end without a LangGraph server, LangStage can also
[serve a graph over AG-UI](reference/agui-server.md).

## Try it

No API key needed. This demo agent shows a tool call and an approval:

<!-- snippet: run server -->
```bash
pip install langstage
langstage run -a langstage_core.demo.tools:graph
```

Send `use a tool`, then `ask me first`. While the approval is waiting, reload the page.

Comparing with LangChain's hosted platform instead? See [LangStage vs LangSmith](comparison.md).
