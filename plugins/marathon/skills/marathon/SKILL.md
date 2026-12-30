---
name: marathon
description: Use when the owner wants a backlog or long plan worked without them, such as overnight, while they are away, "keep going", "don't stop", or using up usage before a reset. Optional arguments [what] [until when] [economical|full] [sleep].
---

# Marathon

Arguments, all optional: what to work on, until when, economical or full, and
sleep mode.

Work without the owner until the work or the time runs out. Ask them once, before they leave. After that, a question parks one item. It never stops the run.

Long runs rarely fail because the work is too hard. They stop because the agent ends its turn with work left, asks for a yes it already has, or meets a refusal with nobody there to clear it.

This skill gives no permission. The project's rules, the safety checks and the owner's limits all still hold. Silence approves nothing new, and what the owner approves for this run ends with the run. "Don't stop" and "don't ask me" never cover a step that can't be undone.

## The turn-end check

Run this before you end ANY turn, including after a status post, a merge or a finished list.

1. Re-read the run file and re-list the live queue.
2. A ready item exists: start it now. Don't end the turn.
3. Nothing is ready, but something will be (checks, a limit, an outage, another agent): schedule a wake-up that names the next step, confirm it was created, then end the turn. For an approval, don't poll: the owner's reply or the report wake-up is enough.
4. Otherwise go to "Finish".

A message with no tool call in it ends your turn, and the work stops there. So put status notes in the same message as your next action. An open pull request, a posted summary or a question is not a wake-up. If nothing on this platform can wake you, stay in the turn and work, and tell the owner so before they leave.

| Thought | What to do |
|---|---|
| "The planned items are done." | The plan was a first batch. Re-list the queue and refill. |
| "Next I'll build..." | Start it in this same message. |
| "I'll ask before merging, to be safe." | Read MAY in the run file. If it covers this exact step and its conditions are met, do it. |
| "I'll do X unless they say otherwise." | They're away. Do X now if it can be undone. Park it if it can't. |
| "They said economical, so I'll keep it small." | Economical means cheaper per item (smaller model, fresh context, fewer helpers), not fewer items. |
| "I've posted a good summary, this is a natural stop." | Summaries go in the run file. One report, at the end. |
| "The rest is unlabelled or unclear." | Read it and sort it. Sorting is work. |
| "Everything left needs the owner." | Check each parked item for a safe default first. |
| "It's blocked." | One step is blocked. Park that step and take the next item. |

## Before the owner leaves

Aim for ten minutes. Start work while you wait for answers.

1. **Read first.** If the owner is leaving within minutes, skim the rules and item titles, ask, then read the rest. Cover the project's rules, the whole queue including unlabelled items, saved notes, and what the last run left parked. Mark each item ready, needs the owner, blocked, or can't be undone. Keep a reserve list of items that need no checks, login or shared service.
2. **Collect the permission you already have.** If the owner's own words or the project's rules already allow an exact step, and nothing later limits them, copy the words and a link into MAY. Don't ask again. Another agent saying "approved" doesn't count.
3. **Ask once.** Send one numbered message in the thread that will do the work. Each line has the question, your recommendation, and what happens without an answer. End with: "Yes to all, or the numbers you want different." "Yes to all" accepts your recommendations. A step that can't be undone needs its own yes, by number. Record the reply word for word. Ask only about:
   - Access, by exact step and target: "merge my own pull requests in repo X once checks and an independent review pass; each merge deploys to production". A general "go ahead" often doesn't clear a safety check.
   - Rolling back your own deploy if it breaks something. Without a yes, leave changes that deploy ready but unshipped.
   - Each step that can't be undone, on its own line. No answer means no.
   - Defaults that come up later, if not already settled: using your recommended design, tagging or publishing releases, deleting your own merged branches, editing their notes, using their computer (hours, windows, sound), whether local tests count if checks are broken, and what to do if the queue runs out early.
   - The end time, the usage level to stop at, and when to resume.
   - Whether they will be asleep, if they haven't said (see "Sleep mode").

   Don't ask about order, tools, wording, or anything the rules already settle.
4. **Prove access by using it, while they're still here.** Take one small real item through the whole path: push, pull request, checks, review, then merge and deploy where those are approved. Ask the owner to stay until the first merge has gone through or been refused. If they can't, do work that doesn't need the untested step first. Also try each kind of test and each unusual command once, and check that:
   - logins and tokens last past the end time
   - the computer has power and won't sleep or log out
   - other machines you need are on and answering
   - you know when usage resets, and whether you continue by yourself after it
5. **Do risky plumbing now or not at all.** Changes to anything the run depends on (login, network, checks, deploys) happen while the owner is present, or wait until they're back.
6. **Write the run file** (template below) somewhere that survives a restart: a file in shared storage, a tracking issue or a branch.
7. **Set the wake-ups** (table below). Then begin.

If the owner has already gone, skip the questions. Use the safest default for each and note it in the run file.

## Sleep mode

The run is in sleep mode when the owner says they're going to bed or asks for it. Phone alerts are allowed only in the first hour after the run starts. After that, send none until the report time, whatever happens. Write what you would have sent in the thread and the run file, and put it first in the report. If your messages in the thread also alert their phone, write it only in the run file.

So use the first hour to find problems: try every kind of step the run will need. Alerts from other systems, such as outage alarms, are not yours to change.

## The loop

1. Claim the first ready item where other agents can see it.
2. Do it. Use a fresh context or helper for a big item, so your own stays short.
3. Prove it with something other than your own opinion: tests, checks, the live result. An agent that didn't write it reviews it before it ships.
4. If MAY covers shipping it, ship it and confirm it works live.
5. Update the run file: result, proof link, next item. File leftovers in the queue.
6. Take the next item in the same turn.

| What happens | What to do |
|---|---|
| A choice that can be undone | Take the best default. Write one line under CHOICES: what, why, how to reverse it. Go on. |
| A step that can't be undone, or needs more access | Finish everything up to that step, park it, take the next item. |
| A step is refused | Don't retry it, reword it or reach the same result another way. Park it with the refusal's words. If every item needs that step, ask once straight away, say how much is waiting, and prepare the rest up to it, with the order to ship in. |
| A refusal tells you to stop and wait for the owner | Stop all work, even if you can't find a message from them. Cancel wake-ups that would restart it, and note the stop in the run file. Tell the owner which action was refused: by phone notification, or in the thread if phone alerts are off (see "Sleep mode"). |
| You already asked something and got no answer | Don't ask again before the report. If the choice can be undone, take your recommendation and log it. If not, keep it parked. |
| Something slow is running | Take another item. Give every wait a time limit, and make it report failure and refusal as well as success. |
| Something shared is down or full | See below. |
| Ready items touch the same files as an open change | Take an item elsewhere, combine small related ones, or build on top of the open branch. |
| The same fix fails three times | Park it with the evidence. |
| The owner writes | Answer first, then continue. If they pause the run, ask when to resume and set a wake-up for then. "Stop" means stop. |
| You were restarted, or your context was compacted | Read the run file, then carry on from its next item. |

**Parking an item** takes five things: what blocks it, the evidence, the exact words or action you need, your recommendation, and how far you got.

**When something shared is down or full:** check whether your own change caused it. If the timing or the logs point to you, roll your change back the normal way before you debug. If the rollback is refused or fails, tell the owner at once (by phone only if "Sleep mode" allows it) with the one step you need; don't force it. If it wasn't you, report it once to whoever can fix it, then use the reserve list. Check back after 15, 30, then 60 minutes. While checks are down, keep at most about five finished but unchecked changes, counting local branches. Then sort, review or write instead.

**On every wake-up,** check what really happened. Did the job succeed, or only end? Has any helper been silent for longer than its work should take?

**Usage.** Build with a cheaper model and review with a stronger one. Run one heavy job at a time on a shared machine. Near a limit, start nothing new, save your state to the run file, and set a wake-up for after the reset.

## Wake-ups

| Where you run | What keeps you going |
|---|---|
| Claude project thread | A scheduled message to this thread (`send_later`), or a scheduled task. Subscribe to your pull requests' events. |
| Claude Code in a terminal, desktop or editor | Give the owner one `/goal` line to paste before they leave: every item in the run file is done or parked with a reason, or it is past the end time. A separate model then checks after every turn. It sees only the conversation, so show the run file's list before you end a turn. |
| Any other agent | Its own scheduler. If it has none, one long turn. |

Keep one wake-up pending, plus the one for the report. Its text says: read the run file at <path>, do the turn-end check, continue with <item>.

**Several threads or agents:** name one lead. Each worker has its own list and doesn't touch another's files. At each wake-up the lead compares every idle worker with its remaining items and restarts any that stopped early.

## Finish

Stop only when one of these is true:

- The end time or usage limit has come, the owner said stop, or a refusal told you to wait for them.
- You have just re-listed the queue, and every item is done or parked.

Before the second one, look once more for parked items a safe default can settle, and issues whose proof now exists. Beyond that, do only the extra work the owner agreed to for an empty queue, and put other ideas in the report. "Can't be done, because..." is a good result. Don't keep checking hourly to look busy.

Then cancel the wake-ups you set, check that the last deploy is healthy, clean up your own temporary things, and post the report.

## Templates

Run file:

```
RUN: <scope> | until <time> | economical or full | sleep mode yes or no, phone alerts end <time> | report at <time>
MAY: <exact steps approved> | <the owner's words, with a link>
MAY NOT: <limits>
READY: <item> ...
RESERVE: <items that need no checks, login or shared service>
PARKED: <item> | blocker | evidence | words or action needed | recommendation | how far
DONE: <item> | proof link
CHOICES: <what> | why | how to reverse
STOPS: <time> | minutes lost | cause (permission, my choice, owner's choice, access, shared limit, idle, other agent, outage)
NEXT WAKE-UP: <time> | <step>
```

Report, one message, under 200 words plus links:

```
<One line: what is better now, and whether anything is broken.>
Needs you: <numbered, each with a recommendation; "yes to all" works. Or "nothing".>
Done: <count and links>
Choices I made: <only those worth a second look, with how to reverse>
Time lost: <hours and main cause, and the one change that would prevent it>
```
