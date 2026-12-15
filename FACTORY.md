# FACTORY

How this factory is set up, why it is set up that way, what it cost, and how it catches
work that is wrong. Written so that another team can stand the same factory up for a
different problem without asking us anything.

The factory itself names nothing about the problem it solves. The task arrives in the room
as a message, with its specification, and nothing else about this track is in `mandates/`.

## 1. Seats

Three seats, one room, one shared working folder. Each is a local BAND Desktop agent with
its own seat identity, its own mandate file, and its own account for the model it runs.

| Seat (`@handle`) | Mandate | Harness | Model | Owns | Cannot |
|---|---|---|---|---|---|
| **Planner** (`@planner`) | `mandates/planner.md` | OpenCode | `opencode/big-pickle` | the plan, the order of work, every handoff, the status file | write code, judge work, lower a completion criterion |
| **Builder** (`@builder`) | `mandates/builder.md` | OpenCode | `opencode/deepseek-v4.1-flash-free` | implementation, the unit's own run of its check, commits | declare a unit done, edit or skip a check, start later material |
| **Reviewer** (`@reviewer`) | `mandates/reviewer.md` | OpenCode | `opencode/nemotron-3.5-lightning-free` | independent verification from the committed revision, the verdict | edit code or checks, weaken a check, reopen a verdict without evidence |

Seats run on the host, in the same folder (`Direct host workspace`), so the commits each
seat makes are the commits in the submitted repository — not a copy nobody can see.

The three run different models on purpose. It costs nothing extra on a free provider tier,
it spreads per-model rate limits across the run, and it makes a correlated blind spot less
likely: a reviewer that is the same model as the builder tends to accept the same mistake.

### Why three, and why these three roles

- **Three is the smallest number that can separate making, checking and deciding.** One
  seat that builds and judges produces a fast green run and no evidence. The event scores
  teamwork on whether the work was distributed, so the roles have to be real.
- **The planner is the coordinator, not a fourth seat that only plans.** With a separate
  coordinator, half the room's traffic is coordination about coordination. Making the lead
  the planner keeps every handoff purposeful, and it means the seat that owns the completion
  criteria is also the seat that decides what happens next.
- **The builder may not declare a unit done, and the reviewer may not fix code.** Those two
  prohibitions are what make "checked" mean checked. A reviewer who can edit is an
  implementer with a second opinion.
- **No seat may ask the human anything during a run.** That is the point of the exercise
  and it is written into all three mandates: questions terminate in the room, and an
  unresolvable ambiguity becomes a recorded blocker, not a pause.

## 2. Handoff protocol

One unit of work at a time, and every handoff is a message in the room.

1. **Planner → Builder.** One unit: id, goal, `done_when`, the check command, the absolute
   path of the working folder, and the relevant part of the specification **quoted in
   full** in the message. A handoff never says "see my last message" or "read the room":
   seats address a message by `@handle`, and what is not in the message can be missed.
2. **Builder → Reviewer.** The commit hash, the files, the command, the verbatim output.
   The reviewer works from that commit in a scratch directory, so a passing test that was
   never committed does not count.
3. **Reviewer → Planner or Builder.** Pass goes to the planner, which starts the next unit.
   A reject goes to the builder with the smallest reproducing command, expected and actual
   value, and where it suspects the cause.
4. **Planner → room.** When a stage is passed, the planner posts the complete revision
   before any later material is opened.

`plan.yaml` (the unit list) and `STATUS.md` (done / in flight / blocked) live in the working
folder, so the room's state survives a seat that loses its context.

## 3. Stage discipline

The factories that lose points here are the ones that design stage 1 around stage 4. Ours:

- Each stage is built from **its own specification**, from the previous stage's code, and a
  finished folder is frozen: no seat opens a later specification before the folder before it
  is final, and no folder changes after that.
- Every stage folder is a complete, buildable service of its own — its `Dockerfile`, its
  `RUN.md`, its source. The chain is what scores, so an earlier folder is fixed before a
  later one is started.
- Before a stage is declared done, the reviewer re-reads its specification and lists what
  the shipped checks never asked, then tests those by hand. The shipped checks are a sample
  of the contract; a green run on them is not evidence that the stage holds.

## 4. How it catches a bad result

- **Independent verification from the committed revision.** The reviewer never runs in the
  builder's working copy. A unit that only passes before commit is a unit that fails.
- **Specification beyond the checks.** The reviewer's mandate requires it to say what it
  tested *beyond* the check it was given, which is the only place the sample-versus-contract
  gap gets closed.
- **Three strikes, then a blocker.** A unit rejected three times in a row is recorded with
  its evidence and the run continues on the units that are not blocked. The factory does not
  quietly retry the same attempt, and it does not stop the whole run for one unit.
- **Checks are never the reviewer's to change.** A failing check stays; if the check itself
  looks wrong, the planner decides, and the decision is in the room.
- **The human reads the end of the room, not the middle.** The final report from the planner
  names what passed, what was rejected and why, and what is blocked.

## 5. What we tried that did not work

- **Rehearsing the protocol without a model.** Before the seats existed we wrote a
  deterministic stand-in for the handoff loop (a plan → build → verify cycle with permission
  checks and a three-strike escalation) and ran it against a toy task. It proved the message
  shape and the escalation rule, and it proved nothing about whether a model can follow them.
  It was removed from this repository before the submitted tree was laid out — the commits
  that added and removed it are still in the history — because a simulator is not the factory.
- **Gemini CLI on a free Google account.** Our first plan was three seats on the free tier
  of Gemini CLI. That free tier no longer serves personal Google accounts, so the plan would
  have met a login wall on the first day. We moved to harnesses that have a free path today,
  and checked the model ids before writing them into the mandates.
- **Planning the seats around a shared model.** One model for all three seats is cheaper to
  reason about, but it makes review a mirror rather than a check, and it puts the whole run
  behind one rate limit. Rejected.
- **A five-seat design.** Two coordinators, a builder and two reviewers. It spreads the work
  thinner, doubles the handoffs, and on a free tier it burns the shared quota on
  coordination. Rejected; three seats with real prohibitions did better on the toy run.

## 6. Cost and time

OpenCode Zen models on the free tier: hosted, no card, **$0 in model spend** for the
submitted run. The only cost is the machine that runs the seats and the checks.

| Measured on the submitted run | Value |
|---|---|
| Seats | 3 |
| Harness(es) | OpenCode (hosted free-tier models) |
| Model spend | $0 |
| Wall-clock, first seat message → final report | _filled from `room.json` at submission_ |
| Stage folders completed | _filled at submission_ |
| Rejections that changed the work | _filled from `room.json` at submission_ |

`usage.json` covers Claude Code and Codex session logs only; these seats run another
harness, so their model, provider and spend are reported here and in `README.md` instead,
as the participant guide asks.

## 7. Standing the factory up (another team, another problem)

1. Install BAND Desktop, create a free BAND account, and open a room.
2. Install the coding agent(s) your seats will run and sign each one in; in Band Desktop,
   turn the runtime on in **Settings → Integrations** and let it find the program.
3. Create three local agents **in that room**, name them `Planner`, `Builder`, `Reviewer`,
   give each its own runtime/model and `Direct host workspace` mode, with the working
   directory set to the absolute path of your result repository.
4. Paste each of `mandates/*.md` into its seat as the standing instruction — and correct the
   `Harness:` / `Model:` lines to what that seat actually runs.
5. Check the wiring before you need it: have the planner `@mention` the builder with a
   one-line task and the builder reply. Gate 2 of the event is exactly this exchange.
6. Dispatch one task, with its specification, to the **planner** only. After that, say
   nothing: the run you are judged on contains no steering, approvals or reruns.
7. When the run ends, download the room from the BAND console (full session, unchanged) and
   commit it as `room.json`.

Nothing in steps 1–7 is specific to the problem this repository solved. Point these
mandates at a different specification and the same three seats will run it.

## 8. What we would change next time

- Add a fourth seat for review only once the builder is genuinely the bottleneck: two
  reviewers on one builder is faster to write and slower to finish.
- Give the reviewer the specification first, before the builder posts anything, so its list
  of what the checks do not cover exists before the implementation biases it.
