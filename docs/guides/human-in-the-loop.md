---
title: Human approval for LangGraph agents
description: Make a LangGraph agent stop and ask with interrupt() or HumanInTheLoopMiddleware, and see how each LangStage app shows the question and resumes.
---

# Human-in-the-loop

When your graph calls LangGraph's `interrupt(...)`, or uses LangChain's
`HumanInTheLoopMiddleware` (deepagents' `interrupt_on=...` uses it), the turn
pauses and waits for a person. Every LangStage surface shows the pause, collects a
decision, and resumes the same thread with it. This page covers the shared
vocabulary and how each surface presents it.

## Ask from your own graph

`interrupt(...)` returns the person's answer, and a plain question gets a plain answer.
**Approve** is `True` and **Reject** is `False`, so LangGraph's usual `if interrupt(...):`
works on every surface:

<!-- snippet: run -->
```python
from langchain_core.messages import AIMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import interrupt

def refund(state):
    if interrupt({"question": "Send the refund?", "amount": "40 EUR"}):
        return {"messages": [AIMessage("Refund sent.")]}
    return {"messages": [AIMessage("Cancelled, nothing was sent.")]}

builder = StateGraph(MessagesState)
builder.add_node("refund", refund)
builder.add_edge(START, "refund")
builder.add_edge("refund", END)
graph = builder.compile()
```

| The person chooses | `interrupt(...)` returns |
|---|---|
| **Approve** | `True` |
| **Reject** | `False`; a typed reason isn't passed on |
| **Respond** | the text they typed, as a string (`"94110"`, `"true"`). A complete JSON object or array arrives as a dict or list. |
| **Edit** | the edited arguments |

To get the reason, or to limit the choices, put `allowed_decisions` in the payload. The
answer is then the decision list described below:

<!-- snippet: skip -->
```python
answer = interrupt({"question": "Send the refund?", "allowed_decisions": ["approve", "reject"]})
decision = answer["decisions"][0]      # {"type": "reject", "message": "Too much"}
```

!!! warning "Changed on December 29, 2026 (langstage-core 1.1.0)"
    Before this, a plain `interrupt(...)` got `{"decisions": [{"type": "reject"}]}` from the
    web app and the editors. That dict counts as true, so with `if interrupt(...):`
    **Reject ran the action**. Upgrade if you use that pattern. If your graph reads
    `interrupt(...)["decisions"]`, add `allowed_decisions` to the payload as above; until you do,
    the turn ends in an error that says so, and the action doesn't run.

To put an approval in front of a tool you didn't write, use `interrupt_on` instead:
`create_deep_agent(..., interrupt_on={"execute_cell": True})`.

## Decision verbs

LangStage uses one vocabulary, the `HumanInTheLoopMiddleware` verbs. The legacy
LangGraph `HumanInterrupt` spellings are accepted as aliases, in any case.

| Verb | What it does | Payload | Accepted alias |
|---|---|---|---|
| `approve` | Run the action as proposed. | `{"type": "approve"}` | `accept` |
| `edit` | Run it with changed arguments. | `{"type": "edit", "edited_action": {"name": "…", "args": {…}}}` | none |
| `reject` | Don't run it, optionally with a reason. | `{"type": "reject", "message": "…"}` (`message` optional) | `ignore` |
| `respond` | Answer with text instead of running it. | `{"type": "respond", "message": "…"}` | `response` |

- **What the interrupt allows.** An `interrupt` frame carries `allowed_decisions`,
  always in the canonical verbs. It comes from the interrupt's own configuration
  (the middleware's `review_configs[*].allowed_decisions`, or a legacy
  `HumanInterrupt`'s `config`), so an approve-only interrupt advertises exactly
  `["approve"]`. All four are listed only when the interrupt says nothing.
- **Aliases are translated only where needed.** When the pending interrupt is a
  `HumanInTheLoopMiddleware` request, core rewrites an alias (`accept`) to its
  canonical verb (`approve`) before resuming, because the middleware rejects the
  alias. Any other interrupt, such as your own `interrupt(...)` or a legacy
  `HumanInterrupt`, gets a `resume=` payload you write yourself exactly as sent.
- **One decision per action.** An interrupt can ask about several actions at once
  (`action_requests`). Send one decision per action, in order.

## Checking a verb before you resume

Core doesn't refuse a disallowed verb on resume, so a surface (or your code)
should check first. The helpers are top-level in `langstage_core`:

<!-- snippet: run -->
```python
from langstage_core import DECISION_ALIASES, DECISION_VERBS, is_allowed_decision, normalize_decision

allowed = ["reject", "approve"]              # frame["allowed_decisions"]
print(normalize_decision("accept", allowed)) # approve   (alias -> canonical)
print(normalize_decision("edit", allowed))   # None      (not allowed here: refuse it)
print(is_allowed_decision("ignore", allowed))# True      (ignore == reject)
print(DECISION_VERBS, DECISION_ALIASES)
```

`normalize_decision(verb)` with no `allowed` list just maps an alias to its
canonical verb.

`decision_problems(frame)` and the task board's resume check the verbs only for a
middleware pause. Since core 1.0.70 an `interrupt` frame says which kind it is
(`"hitl": true`), and an answer to your own `interrupt(...)` is passed through as
sent. Since core 1.0.72 a pause counts as a middleware request only when its payload
has the full `HITLRequest` shape: both `action_requests` and `review_configs` lists,
and a `name` on every action. Your own `interrupt({"action_requests": [...]})` without
that shape is answered in your graph's own vocabulary.

## Resuming from Python

Resume by running the next turn on the **same `thread_id`** with `resume=`. It takes
the `{"decisions": [...]}` envelope, or a `Command` from `create_resume_input(...)`.
This example uses the keyless tool demo, whose `"ask me"` interrupt allows
`respond` and `approve`:

<!-- snippet: run -->
```python
import asyncio
from langstage_core import create_resume_input
from langstage_core.agui import build_agent, iter_event_frames
from langstage_core.demo.tools import create_tool_demo_agent

agent = build_agent(create_tool_demo_agent())   # build once, reuse across turns

async def main():
    async for frame in iter_event_frames(agent, "ask me", thread_id="s1"):
        if frame["type"] == "interrupt":
            print("allowed:", frame["allowed_decisions"])
        if frame["type"] == "complete":
            print("outcome:", frame["outcome"])            # interrupted

    decision = create_resume_input(decisions=[{"type": "approve"}])
    async for frame in iter_event_frames(agent, "", thread_id="s1", resume=decision):
        if frame["type"] == "content":
            print(frame["content"], end="")
        if frame["type"] == "complete":
            print("\noutcome:", frame["outcome"])          # complete

asyncio.run(main())
```

`create_resume_input` suits a plain `interrupt(...)` too: the graph gets `True` or `False`
(since langstage-core 1.1.1; before that, a reject sent this way counted as a yes).
`decisions_resume([{"type": "reject"}])` builds the same answer without the `Command`. An
answer core can't read, such as `deny`, is refused and the approval stays pending.
It becomes `False` for a plain `interrupt(...)` and the decision list for an approval request,
as in the LangStage surfaces.

`build_agent` attaches an in-memory checkpointer when your graph has none, so the
paused thread is still there for the resume. Keep the same `agent` object: a new
in-memory checkpointer would not know the thread.

A resume for a thread that isn't paused ends with an `error` frame (`RUN_ERROR` when
served), `nothing to resume: thread 's1' is not paused on an interrupt …`, and the
graph doesn't run. That covers an approval answered twice (a double click, a second
tab, a retry) and a thread a restart forgot. Before langstage-core 1.0.74 the first was
a blank turn and the second ran the agent with no prompt. The error is a
`NothingToResumeError`, a subclass of `InvalidDecisionError`.

An answer that arrives while the first is still being carried out gets the same error, so
the approved step runs once (langstage-core 1.0.80). A second *message* on a busy thread
waits for the running turn instead. This holds within one process: several workers that
share a durable checkpointer need their own lock per thread.

If you stop reading a stream before it ends (a `break`, or an exception in the loop) and
still hold a reference to it, as a notebook cell does, call `await frames.aclose()`.
Otherwise the next message on that thread waits until the stream has sat unread for 5
seconds, then stops it and goes ahead (langstage-core 1.0.81).

### Several approvals at once

When parallel branches each pause (a fan-out or supervisor graph whose sub-agents
each have an approval-gated tool), the turn sends one `interrupt` frame per approval,
and each frame carries its `interrupt_id` (langstage-core 1.0.79). Answer them by id:
`resume={interrupt_id: {"decisions": [...]}, ...}`. Each answer is checked against its
own request, and a map that names only some of them leaves the rest pending. An
un-keyed answer can't say which approval it is for, so it is refused with an
`InvalidDecisionError` that lists the pending ids. A paused task lists every approval
in `task["interrupt"]["interrupts"]`, and `runner.resume(task_id, {interrupt_id:
[decisions], ...})` takes the same map.

The web app shows a section for each approval, in the chat and on the board, and sends the
answers together once every section has one (0.14.11). Its `POST /api/chat/interrupt` and
`POST /api/tasks/{id}/resume` take `decisions` as `{interrupt_id: [decisions], ...}`. The
terminal asks them one at a time, "Approval 1 of 2", and `--no-interactive` approves them
all (0.6.72). The JupyterLab sidebar (0.6.70) and the VS Code panel (extension 0.6.13
with sidecar 0.5.55) show a card for each, and send the answers together after the last
one. `@langstage` gives them all the same answer, with the verbs they all allow and never
`edit`.

### A message sent during a pending approval

A plain message sent while the thread is paused doesn't reach the agent: the pending
approval comes back instead. Since langstage-core 1.0.79 those `interrupt` frames and
the closing `complete` carry `message_dropped: true`, so a surface can say "answer the
approval first". Answer it, then send the message again.

The task engine takes the same decisions: a delegated task that interrupts parks
in `review_needed` until you call `await runner.resume(task_id, [{"type": "approve"}])`.
See [Shared core](../core.md#delegate-work-to-a-background-task).

Over HTTP, an AG-UI client resumes with `RunAgentInput.resume` (ag-ui-langgraph
0.0.43 and later). See [Serve over AG-UI](../reference/agui-server.md#notes-for-ag-ui-client-authors).

## How each surface presents a pause

| Surface | What you see | How you answer |
|---|---|---|
| **Web** (`langstage`) | An "Action Requires Approval" dialog listing each action, its description and its arguments, one row each: text with its real line breaks, other values as JSON with their type. Characters you can't see (a tab, a zero-width space, a right-to-left override) are marked, and a long value says how much there is. | **Approve**, **Reject**, **Edit** (on each action, a box per argument, or **Edit as JSON** to add or remove one) and **Respond** (a text answer). Each control appears only if the interrupt allows that verb. With an edit open, the button reads **Approve with edits**: it sends your edit and approves the other actions; a value that isn't valid JSON is reported under its box and nothing is sent. On the task board, a paused task sits in **review**; open it to see the request and answer it with the same controls. |
| **Terminal** (`langstage-cli`) | Each action with its description in full (a custom one; the default only repeats the arguments and is left out) and **every** argument as `name=value`, each in full up to 1,000 characters; a longer one ends with "… (N more characters)" and the menu offers **Show full arguments**. Control characters are escaped, so an argument can't forge prompt text. | An arrow-key menu: approve all, reject all, or type a custom decision as JSON. A plain `interrupt("What is your name?")` asks for a free-text answer and resumes with the text you typed: `94110`, `true` and `null` arrive as strings. A complete JSON object or array arrives as a dict or list. Invalid JSON asks again; **Exit** or Ctrl-C leaves the turn paused (exit `2`); the printed `-c` / `--resume` command asks the pending approval again at once. |
| **JupyterLab** (`langstage-jupyter`) | The action inline in the chat sidebar. An approval for `execute_cell` or `delete_cell` shows the cell's code; if the cell changes before you approve, nothing runs and it asks again (0.6.72). | **Approve**, **Reject** and **Edit** buttons, shown per `allowed_decisions`. |
| **VS Code panel** (`langstage-vscode`) | An approval card with each action and its arguments. | **Approve**, **Reject** (optional reason), **Respond** (text), **Edit** (a JSON editor prefilled with the arguments). A request about several actions gives each its own buttons, plus **Approve all** and **Reject all** (extension 0.6.14). See [The LangStage panel](../stages/vscode.md#the-langstage-panel). |
| **VS Code `@langstage`** (Copilot chat) | Each action (name, description, arguments) in the chat response. | **Approve**, **Reject**, **Respond…**, **Edit…** buttons, or `@langstage /approve`, `/reject [reason]`, `/respond <text>`, `/edit <json>`. See [VS Code](../stages/vscode.md#answering-an-interrupt-in-langstage). |
| **`langstage-agui -m`**, **`langstage chat`**, **`langstage-jupyter --ask`**, **`langstage-vscode-sidecar --message`** | The pending action on stderr. | These are one-shot runs, so they exit `2` ("paused"; see [Exit codes](../reference/exit-codes.md)). Resume from Python, a UI, or the sidecar's `--repl`. |
| **`langstage-vscode-sidecar --repl`** | The action and its allowed verbs. | Type `:decision <verb>` or just the bare verb: `approve`, `reject [<text>]`, `respond <text>`, `edit <json>`. |

In scripts, the terminal needs a person at the keyboard to approve. If stdin
isn't a terminal, `langstage-cli` stops rather than approve something nobody saw
(exit `2`, "paused", from 0.6.36). Pass `--no-interactive` to auto-approve on
purpose.

!!! tip "Try it without an agent or key"
    `langstage-cli -a langstage_core.demo.tools:graph "ask me"` in a terminal, or
    `langstage run --agent langstage_core.demo.tools:graph` and type "ask me", or
    `langstage-vscode-sidecar --demo=tools --repl` and type `ask me`, then `approve`.
