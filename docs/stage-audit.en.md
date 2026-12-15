# Stage audit — what the shipped checks never ask

Read this **after** the run, to decide what the factory actually reached, and use it for
`FACTORY.md` and the presentation. Do not paste it into the room and do not fix code
yourself afterwards: a fix you write is hand-built code, and a second run is a rerun.

Source: `challenges/exposure/spec/stage-1.md` … `stage-4.md`. Each line is a statement the
spec makes; the shipped sample tests cover only a fraction of them.

## Stage 1

| Area | Statement worth checking by hand |
|---|---|
| Order of checks (§4) | token → permission → path ids → body → repeated key → `stale_time` → state. A request that is both stale and malformed must answer the body error, not `409`. |
| Bodies (§4) | An **extra field** anywhere in a body is `422 validation_failed` — including inside a range, a scan entry, a reset document. |
| Versions (§3) | `1.2` and `1.02.0` are `422`; `1.10.0 > 1.9.0`; a version component of 10 digits is invalid; `0` alone is valid. |
| Names and ids (§3) | Package `^[a-z0-9][a-z0-9-]{0,63}$`; ids `^[A-Za-z0-9_.:-]{1,64}$`; ordering is by string, so `d10 < d2`. |
| Tokens (§5) | Exactly one of `role`/`team_id`; a token held **or previously held** by anyone is `409 token_taken`; the old token stops working; the response never repeats the token. |
| Scans (§8) | Empty `packages` list; duplicate package `422`; unreleased pair `409 unknown_release`; `packages` in package order; `last_scan_day` null before the first scan. |
| Exposures (§9) | Opened by publication as well as by scan; `fix_by` buckets 7 / 30 / 90 / 180 at severity ≥90 / 70–89 / 40–69 / <40; `overdue` only when the day is **greater** than `fix_by`; an exposure that closes and re-opens is a new one. |
| Listing (§9) | `limit` 1–500 (default 100), `after` cursor form, `has_more`; another team's deployment is `404`, not `403`. |
| Plans (§10) | One plan per day (`409 already_planned`); at most one upgrade per deployment and package; rule 4 — fewer than `slots` only when no further upgrade would close an open exposure; the plan does not change what a deployment runs. |
| Weights (§11) | `criticality × severity × (10 if exploited) × (5 if overdue)`, criticality as of that day; `summary.day` is the highest accepted day; `exploited_open` counts open exposures already exploited. |
| Retries (§12) | Header required (1–200 chars); scope is the **caller**, so it survives a token change; a repeated key returns the first response **including a refusal**; same key + different body or path is `409 idempotency_key_reuse`; the repeat is recognised before `stale_time`; it survives a restart. |
| Restart (§2) | Kill the container with no chance to shut down, start it again: every response already sent stays true, and retries still resolve. |
| Export/import (§13) | Export → import into a fresh container → behaviour identical, including completed §12 responses; a foreign document is `422`. |
| Policy (§14) | The starting policy is the floor, not the goal: a better ranking of which exposures to close first lowers the quarter's loss. |

## Stage 2

| Area | Statement worth checking by hand |
|---|---|
| Ecosystems | Missing `ecosystem` means `plain`; any other value `422`; `(ecosystem, package)` is the package, so `wren libz` and `crane libz` are different; every record that names a package carries its ecosystem; `packages` ordered by ecosystem then package. |
| Version grammars | `plain` as stage 1; `wren` pre-release rules (numeric vs alphanumeric identifiers, longer pre-release is newer, build metadata ignored); `heron` epoch, 1–5 components, zero-padded comparison, suffix order `dev < a < b < rc < none < post`; `crane` epoch with `:`, upstream starting with a digit, revision default `0`, `~` sorts before end-of-run, letters before `.` before `+`. |
| Same version | Two texts that order equal are the same version everywhere (release, range, scan, plan). A record echoes the text it was given. Versions longer than 64 characters are `422`. |
| Slots | Upgrades of one non-`plain` package to the **same version** share one slot across deployments; each `plain` upgrade takes its own; rule 4 counts slots. |
| Yanks | Unreleased version `409 unknown_release`; second yank `409 already_yanked`; answer names the release as released; a yanked release is never planned to, but a scan may report it. |
| Freezes | `from ≥ day`, `until ≥ from`; a team may freeze only its own deployment; a frozen day excludes every upgrade of that deployment whatever its windows. |
| Import | A stage-1 export imports with every package `plain`, and completed responses still replay. |
| Dashboard | No token needed and nothing loaded from another host; before `dashboard-open` succeeds, no `summary-*` or `exposure-*` element is visible; a wrong token shows `dashboard-error` **with no part of the fleet**; `dashboard-refresh` keeps token and filter; the select has five options with the empty value first; exactly the first 50 rows, in the API's order; row test ids embed `deployment_id/advisory_id`; state is `exploited`, else `overdue`, else `open`. |

## Stage 3

| Area | Statement worth checking by hand |
|---|---|
| `requires` | Up to 10, same ecosystem, never the release's own package, at most once each, target may have no release; the release record always shows `requires`, `[]` when empty. |
| `via` | Every top-level package that reaches the exposed package through requirements, in package order, without repeats, the package itself when it is top-level, and `[]` when nothing reaches it. |
| Plan rule 3 (new sentence) | After a deployment's upgrades are carried out **together**, every requirement of an upgraded package holds **and** every requirement on an upgraded package holds — a solution that breaks a client's pinned range does not count. |
| Plan rule 4 (replaced) | Fewer than `slots` only when no set of upgrades of one deployment, addable together, would close an open exposure — the spec's example needs three and two slots is allowed to fail. |
| `as_of` | 0 … highest accepted day, else `422`, checked after `limit` and `after`; exposures, their `version`/`via`, `exploited`, `overdue` and the summary are all as of that day; deployments show the criticality, windows and latest scan up to that day. |
| Import | A stage-2 export imports with `requires` empty and ecosystems kept; afterwards `as_of` must be at least the highest day the document records. |

## Stage 4

| Area | Statement worth checking by hand |
|---|---|
| Amendments / withdrawals | Amendment carries `day` and at least one of `ranges`/`severity`; withdrawal carries `day` only; amending, withdrawing or exploiting a withdrawn advisory is `409 withdrawn`; the record always carries `amended_day` and `withdrawn_day`. |
| Late exploits | `since` is 0…`day`; `since` before `published_day` is `409 before_publication`; the advisory's `exploited_day` becomes `since`. |
| Moments | Requests are ordered by `day`, then by the order accepted; what a deployment runs, what an advisory covers (`ranges`/`severity` at that moment, nothing before publication or after withdrawal) and therefore every exposure and `fix_by` are worked out by moment — including when a **late** scan or amendment changes an earlier day. |
| `fix_by` on read (§9 restated) | `opened_day` plus the bucket for the severity **as read** — the day you ask for (`as_of`) or the highest accepted day — not the severity at the time it opened. |
| Late scans | Up to 14 days below the highest accepted day, lower is `409 stale_time`; an older scan governs only until the next later scan; `last_scan_day` is the highest day among the deployment's scans. |
| `known` | Only with `as_of`; `known ≥ as_of` and `≤` highest accepted day, else `422`, checked after `as_of`; the answer is day `as_of` as if only the requests accepted before the first request with `day > known` had happened. |
| Acceptances | `until ≥ day`; unknown or another team's deployment `404`; no open exposure (including an unknown advisory) `409 not_exposed`; idempotent; `accepted_until` is the highest `until` among acceptances covering the day read; an accepted exposure is not overdue and weighs 0 on that day; rule 4 does not count an exposure accepted on the plan's day. |
| Failed upgrades | A team may not carry out an upgrade; the deployment keeps running what it ran and the scanner reports only when something changed. |
| Import | A stage-3 export imports with nothing amended or withdrawn and no acceptances; afterwards a scan dated before the recorded highest day is `409 stale_time` and `known` must be at least that day. |

## How to record what was reached

For each stage folder: `claimed stage: N` on the shipped checks (isolated mode), plus which
rows above the reviewer actually exercised. A stage whose shipped run is green but whose spec
statements were never tested is a stage the full judging suite may reject — that difference
is exactly what the Factory and App criteria read.
