# Room dispatch — the exact text to paste into the BAND room

This is the **only** human input of the run that is judged. Everything the seats need is in
it; nothing is sent after it until the coordinator's final report.

## Before pasting — fill in three values

| Placeholder | What to put | Example |
|---|---|---|
| `<WORKSPACE>` | the folder that holds both the challenge checkout and the result repository, as an **absolute** path the seats can resolve | `C:\Users\hansang\band-work` or `/Users/hansang/band-work` |
| `<CHALLENGE>` | the kickoff checkout folder inside it | `<WORKSPACE>\starfield-buildathon-2026` |
| `<RESULT>` | the result repository folder inside it (this repository) | `<WORKSPACE>\result` |

The seats work in `<RESULT>`. `stage-N/` folders must be empty or absent when the run
starts; the band creates them.

## A. One dispatch for all four stages (recommended)

Paste this to **`@planner`** only, in the room where all three seats are present.

```text
You are the lead seat for our factory. Build all four stages of the task below, coordinating
the other seats, and keep every stage in its own complete, buildable folder.

Workspace root: <WORKSPACE>
Working folder for the challenge package: <CHALLENGE>
Track: exposure
Result repository: <RESULT>

The task: read the participant guide at <CHALLENGE>/docs/participant-guide.md as the rules,
and build the Exposure service specified in
<CHALLENGE>/challenges/exposure/spec/stage-1.md through stage-4.md.

Rules for this run:
- Build each stage from its own spec, starting from the previous stage's code. Copy the
  previous stage folder forward, widen the copy, and leave the earlier folder unchanged.
- Do not open a later stage's spec until the stage before it is complete and has passed its
  checks, and do not change an earlier folder once a later spec is open.
- Every folder needs its own Dockerfile, RUN.md and source, and must build and serve from a
  clean container with no outbound network at run time.
- Keep every seat busy within the current stage. Run independent work in parallel (review
  while checks run), but run one check at a time: parallel checks overload the machine and
  time out.
- Every handoff is a message in this room that names the seat you hand to by its @handle and
  carries the whole unit: what to build, the completion criteria, the spec text it comes
  from, and the absolute path it goes in. Never point at an earlier message instead.
- Every handoff of finished work carries the full committed revision (commit hash, files,
  the command, its output). Commit as you go; do not amend, squash or force-push.
- Check a stage with:
  python -m harness run --track exposure --repo <RESULT> --stage N --out <CHALLENGE>/checks/sN-01
  and for the final check of each stage add --mode isolated.
  Read the last two lines: "highest contiguous stage" and "claimed stage". A stage folder
  must print "claimed stage: N"; a stage folder that also passes the next stage's suite
  claims nothing, which is why the earlier folders stay as they were.
- A green run on the shipped checks is not the stage: before you call a stage done, re-read
  its spec section and have the reviewer test what the shipped checks never asked.
- Do not ask me anything, and do not wait for me: no questions, approvals, confirmations or
  decisions. Resolve choices from the spec inside the band. If something cannot proceed,
  record the blocker and the evidence in the room and finish the stage with what you have.
- Do not write code yourself if you are the planner; do not declare work done if you are the
  builder; do not edit code if you are the reviewer. The mandates in your seats say the rest.

When the work is done — or when a stage cannot proceed — post a final report in this room:
which stages claimed their stage on the shipped checks, which units were rejected and what
changed because of it, what is blocked and why, and where the result is.
```

## B. One dispatch per stage (only if you want to stop between stages)

Same rules, but the task line becomes the single spec path, and you say nothing between
stages beyond the next dispatch. Anything else — "looks good, continue", a fix hint, a log
you paste in — is steering and is not part of a judged run.

```text
Build the next stage of our factory's task.

Workspace root: <WORKSPACE>
Working folder for the challenge package: <CHALLENGE>
Track: exposure
Result repository: <RESULT>
Spec for this stage: <CHALLENGE>/challenges/exposure/spec/stage-<N>.md

Start from the previous stage's folder: copy it to stage-<N>/ and widen the copy. Do not
change the earlier folder. [for stage 1: create stage-1/ from scratch]

Everything else is as before: handoffs in this room by @handle carrying the whole unit,
commits with each unit, one check at a time, no questions to me, and a final report when the
stage is done or blocked.
```

## What not to do after dispatching

- Do not answer a seat that asks you something, even a one-word "yes". The run is judged on
  autonomy; a seat that has learned it can ask will keep asking.
- Do not paste a failing log, a hint, or a review verdict into the room.
- Do not dispatch the same stage twice.
- Do not edit files in `<RESULT>/stage-N/` yourself: anything committed there that a seat did
  not write is code the band did not produce.
