# Dark Factory — a three-seat band that builds one service

Entry for **Starfield × BAND: Dark Factory Hackathon** (14–21 December 2026).

| | |
|---|---|
| Team | Han-sang Lee (solo), GitHub [@gongback-lab](https://github.com/gongback-lab) |
| Track | `exposure` |
| Factory | BAND Desktop room with three coding-agent seats: Planner (lead), Builder, Reviewer |
| What the band builds | the `exposure` service, one stage per folder, `stage-1/` … `stage-4/` |

## How to read this repository

| Path | What it is |
|---|---|
| `FACTORY.md` | The factory itself: seats, mandates, handoff rules, design choices and what they cost, how bad work is caught. **Start here.** |
| `mandates/` | One standing instruction per seat, named after the seat, each starting with the harness and model it runs. |
| `room.json` | The full session of the room the submitted run happened in, downloaded unchanged from the BAND console. The event log the seats' work traces to. |
| `usage.json` | Tokens per model the seats used, from `python -m harness usage`. |
| `stage-N/` | One complete, buildable service per stage the band finished. Each holds its own `Dockerfile`, `RUN.md` and source. |
| `docs/` | How the run was set up and driven: environment, dispatch text, and the per-stage check the reviewer worked from. Not part of the service. |

Each `stage-N/` is cumulative: `stage-3/` is `stage-2/` carried forward and widened, and it
is graded against every suite up to its own number. A folder that also passes the next
stage's suite claims nothing, so the folders are the band's actual progression, not copies
of one final answer.

## Status

| Stage | Folder | Claimed on the shipped checks |
|---|---|---|
| 1 | `stage-1/` | — |
| 2 | `stage-2/` | — |
| 3 | `stage-3/` | — |
| 4 | `stage-4/` | — |

The status column is filled from `python -m harness run --track exposure --repo . --stage N
--mode isolated`. Only folders the band completed against their own spec are committed.

## Running a stage

From a checkout of the challenge package (`starfield-buildathon-2026/`) with its
virtualenv active:

```sh
python -m harness run --track exposure --repo <this repo> --stage 1 --mode isolated --out checks/s1-01
```

or, by hand, following the stage's own instructions:

```sh
cd stage-1
docker build -t exposure-stage-1 .
docker run --rm -e PORT=8080 -p 8080:8080 --network none exposure-stage-1
curl -s localhost:8080/health
```

`RUN.md` in each folder carries that folder's exact commands.
