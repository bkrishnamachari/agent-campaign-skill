# Agent Campaign 1.6 controller

Run these commands from the [private board directory](REFERENCE.md#start-your-own-board) with Python 3.9+. Copy all dashboard Python files together. Existing boards need no conversion. Finish or reconcile old assignments before bringing their items into the controller. Begin with a fresh backup. Keep board files, observations, lesson details and exports private. Use one board per directory.

See [execution hosts](HOSTS.md) for the optional v1.7 adapter and checkpoint layer.

## 1.4 · Scheduling and recovery

The coordinator chooses strategy. A host starts agents with approved capabilities and collects evidence. The controller reserves slots and validates assignments under the same lock as the board. It never launches processes for skills, kills workers, merges code or grants permissions. When the host lacks a scheduler, run at task boundaries and disclose the gap.

Give items literal repository-relative write paths, dependencies and optional integer priority (higher first). Overlap checks cover declared paths only. Use monorepo mode for mandatory paths. Use a stable identity for each worker. The coordinator and other registered live agents count against the cap.

```sh
python3 campaign.py snapshot
python3 campaign.py schedule alice bob carol
# Alternatively choose the eligible items and workers explicitly
python3 campaign.py propose A=alice C=bob
python3 campaign.py apply
python3 campaign.py pass A TOKEN https://example.org/evidence/1
```

Choose one proposal command per cycle. The automatic scheduler favors review and challenge stages, then priority and inventory order. Supply only available qualified workers. Inspect orders-next.json before apply. Empty orders mean wait for an event or the next periodic inspection. The controller rejects stale proposals, occupied workers, path collisions, unmet dependencies, cap violations, stage changes and self-review. A rejected batch reserves nothing. Read orders.json after apply. Launch each new token once and give its worker the task, stage brief, constraints and relevant validated lessons. Track launch receipts by token outside the board. Reconcile before launching if delivery is uncertain.

A stage pass needs an HTTPS evidence link. Verify the identity, content and revision independently. Use board.py pass for acceptance checks, then set merged_shared after the actual integration and use board.py verify with matching review evidence. A completed pipeline alone grants no progress credit. Retain final audit and CI requirements. Existing board-only workflows remain supported.

```sh
python3 campaign.py fail A TOKEN https://example.org/diagnosis
python3 campaign.py resume A implement "retry with corrected input"
python3 campaign.py reconcile observations.json
```

Fail only after fencing the attempt. Resume at the failed stage or an earlier stage. Redo implementation, tests and reviews if code changes. Reopen after a completed workflow to invalidate dependent work. Stop and release affected active stages first. Recheck the original branch and acceptance criteria after recovery.

The host enumerates sessions, jobs and CI through available authorized tools. Supply a fresh JSON object keyed by attempt token. Example for a local checkout with current Git refs

```json
{"TOKEN":{"session":"live","jobs":["build-7"],"repo":"/work/repo","source":"topic","target":"integration","ci":"pending"}}
```

Session values include live, stopped and completed. Omit the repo triple if unavailable. For a completed pipeline use the last passed token. Compare registered identities, untracked tokens, CI and Git ancestry before adopting or restarting. A missing observation means unknown. Squashed changes need a separate PR check. Reconcile returns advice and refreshes exports. It never marks work done or restarts a process.

data.json owns the authoritative state. snapshot.json shows eligibility, capacity, recent events and transfer suggestions. orders.json lists active assignments. events.ndjson records controller transitions in order. The original board keeps its own activity history. After an interruption verify no live writer remains before removing a stale lock. Run board.py build and campaign.py reconcile to repair derived files. An inconsistent journal blocks mutation until backups are reconciled.

Run a scheduling pass on each stage result, lesson validation, dependency change or material signal, and every 15 minutes. Use `python3 campaign.py signal resource.pressure '*'` to suspend new dispatch until resource.clear. Other signals are proof.breakthrough, worker.failed, strategy.exhausted, review.blocked and dependency.resolved. Replace the star with an item ID for local signals. These record advice in the snapshot. They do not release workers or override evidence requirements.

## 1.5 · Learning and transfer

At reflection, record material discoveries and failed methods once. Skip routine work. Example lesson.json

```json
{"source":"A","author":"alice","outcome":"negative","technique":"Unfold the entire transition before simplification","assumptions":"Large generated terms with nested updates","tags":["lean","updates"],"commit":"0123456789abcdef0123456789abcdef01234567","evidence":"https://example.org/run/1"}
```

```sh
python3 campaign.py learn unfold lesson.json
python3 campaign.py validate unfold dana https://example.org/reproduction
python3 campaign.py transfer unfold C avoided https://example.org/decision
```

Use positive or negative. A fresh validator reproduces the result and checks assumptions before validation. The controller matches any shared item tag across open work, including other repositories. Check applicability before reuse. Record success, failed, avoided or inapplicable with evidence. Reopening a source suppresses its earlier recommendations. Preserve lessons.json with the campaign. Filter for confidentiality and held-out data before sharing. Never inject a lesson into a blinded experiment or edit skills automatically.

## 1.6 · Composable skills

Normal items run implement, test, review and reflect. Mark complex items with `"complex":true` to prepend plan and independent challenge. High risk also adds a second independent review. Challenge scope, assumptions and cost before implementation. During reflection record reusable findings or link the review explaining why nothing needs transfer.

Point `--skills` at a dedicated, trusted directory on every controller invocation, before the command. Each child folder names its stage. Use a single inline JSON object in the YAML front matter of its SKILL.md, for example

```yaml
---
name: proof-check
description: Check the exact theorem and its assumptions.
schedule: {"after":"test","kind":"proof","tags":["lean"]}
---
```

Add the actual instructions below the front matter. Set matching item fields, for example `"kind":"proof","tags":["lean","updates"]`. The optional kind and every requested tag must match. Allowed insertion points are challenge, implement and test. Ties use folder name order. Skills without a schedule stay manual. Malformed schedules fail closed. Keep the registry fixed for the run. A change requires inspecting and reopening affected items. The host loads the selected instructions only after authorization. A schedule cannot replace review, CI or audit gates.
