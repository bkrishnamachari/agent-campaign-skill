# Dashboard reference

See [the controller guide](CONTROLLER.md) for orders, recovery, learning and skill scheduling.

See [execution hosts](HOSTS.md) for capability discovery, worker adapters and portable checkpoints.

## Files

| File | What it does |
|---|---|
| `dashboard/index.html` | The page: layout, style and lists |
| `dashboard/pace.js` | Percent done over time, stalls, what moved it, the line per repo |
| `dashboard/burn.js` | Usage per hour, usage so far, agents at work |
| `dashboard/source.js` | Where the data comes from. Replace this one file to go live |
| `dashboard/data.json` | The record. Holds made-up sample data now |
| `dashboard/data.js` | The same data in a form the page can read from a folder. Written by `board.py` |
| `dashboard/health.js` | Live capacity, alerts, timing and audit status |
| `dashboard/policy.py` | Evidence checks, recovery, allocation and watchdog |
| `dashboard/ci_report.py` | Offline comparison of CI run exports |
| `dashboard/board.py` | Commands that update the board. Python 3.9 or newer, nothing to install |

Open `dashboard/index.html` in a browser. It reads the data again every 30 seconds, so an open page follows along.

## Compare CI runs

Choose comparable hosted runs with the same required work, runner class and cache conditions. Have a single observer save each run once, outside any public repository. With GitHub CLI, run these commands from the private board directory, replacing the repository, board key, IDs and final head SHA.

```sh
repo=OWNER/REPO
fields=headSha,url,status,conclusion,jobs
gh run view 123 -R "$repo" --json "$fields" > before.json
gh run view 456 -R "$repo" --json "$fields" > after.json
head=$(gh pr view 7 -R "$repo" --json headRefOid --jq .headRefOid)
python3 board.py ci myrepo --before before.json --after after.json --head "$head"
```

Other hosts can export the same JSON. Supply one completed run per file, with a full hexadecimal head SHA, HTTPS run URL, status and conclusion. Each job needs a unique numeric `databaseId`, name, status, conclusion and ISO timestamps `startedAt` and `completedAt` with a zone. Only skipped jobs may omit times. Repeat either file flag for more workflows at the same revision. Include each run once. Check pagination, reruns, skipped jobs and workload coverage at the source. The importer cannot detect omitted runs or jobs, authenticate exports or infer required checks.

The dashboard records the comparison in Latest updates. Elapsed seconds span first job start to last completion, including gaps. Machine seconds sum job durations with overlap counted separately. These exclude queueing before the first start, review delay and billing rounding. The last job is not necessarily a merge gate. Failed runs remain visible. A missing timestamp, stale candidate, mixed revision or duplicate run URL aborts the import without changing the board. Missing data is unknown. Collect complete evidence before retrying. Changes to the PR head require new evidence. Entries are historical observations and never certify a merge.

## Start your own board

```
board="$HOME/campaign-private"
mkdir -m 700 "$board" &&
  cp dashboard/source.js dashboard/pace.js dashboard/burn.js dashboard/health.js dashboard/*.py dashboard/index.html "$board/" &&
  cd "$board" &&
  python3 board.py init "Spring clean-up" --mode light --cap 2
```

Use a fresh private directory for each board. Add repos and items to the generated `data.json` before starting agents. Run `python3 board.py validate` and `python3 board.py build`. The build generates `data.js` from your inventory. Use unique IDs for people and agents across all roles. Keep the record and its backups private.

For a v1.0 board, back up the folder first. Copy the new scripts and HTML without replacing your data. Set a cap that accommodates running agents. For completed non-baseline work, populate the verification fields described below using actual evidence or reopen the item. Review the inventory before rebuilding. Do not label missing evidence as baseline.

## Monorepo mode

Follow the private setup above, replacing `--mode light --cap 2` with `--mode monorepo --cap 6`. From the fresh board directory, import the [example inventory](examples/monorepo.json) using its local filename. Replace the example with actual packages, paths and checks before running real work.

```sh
python3 - /path/to/agent-campaign-skill/examples/monorepo.json <<'PYTHON'
import json, pathlib, sys
path = pathlib.Path("data.json")
board = json.loads(path.read_text())
if board["campaign"]["mode"] != "monorepo" or board["items"] or board["repos"]:
    sys.exit("Use an empty monorepo board")
board.update(json.loads(pathlib.Path(sys.argv[1]).read_text()))
path.write_text(json.dumps(board, indent=2))
PYTHON
python3 board.py validate && python3 board.py build
python3 board.py summary
python3 board.py set P1 --status in_progress --agent contracts-builder
```

Use exactly one repo. Every item has a `workstream` label, a nonempty list of `paths` and optional `depends_on` IDs. Paths are literal, case-sensitive Git file or directory names with forward slashes, relative to the root. Use canonical spelling without globs, aliases or trailing slashes. Shared read-only inputs need no reservation. Record logical dependencies separately from paths.

The summary recommends a disjoint batch. The CLI checks again under the board lock. Active items reserve paths through review and shared-merge verification. A directory conflicts with its descendants. Unfinished prerequisites and cycles prevent premature starts. In the example P1 and P4 share a lockfile. Once P1 is verified, P2, P3 and P4 can proceed concurrently. P5 waits for all three.

A reservation governs board assignments only. It cannot stop arbitrary Git writes. Use the same physical board for all writers. A custom database needs equivalent transactional checks. Stop the writer before marking work blocked, waiting for the user or queued, as these states release paths. To transfer ownership, block with an explicit reason, then claim with the new agent. Verify actual paths in review. Run `audit` with a single `--green platform=URL` pointing to the complete workspace checks.

## Monitoring and allocation

Full mode defaults to six slots. Light mode defaults to two and permits one repo. All running agents, including silent ones, occupy slots until stopped. The coordinator should register itself with `python3 board.py agent hub --role coordinator`. A light-mode coordinator may build and perform lead duties. Keep one slot available for independent review. Use `summary` for suggested assignments, then adjust for deadlines, budget and actual throughput.

Run this command from a scheduler separate from the coordinator, for example with a cron entry using absolute paths.

```cron
*/5 * * * * /usr/bin/python3 /path/to/campaign-private/board.py watch
```

Route output and failures to an authorized supervisor. Exit 0 means quiet or frozen, 2 indicates a watchdog alert on a valid invocation. Treat any other failure as a monitor fault. Test delivery before relying on unattended operation. The command reads the atomic JSON record even if a writer left a lock. It cannot wake an agent itself. Check actual job ownership before replacing anyone. A missing coordinator triggers an immediate alert. On resume, restart the schedule too.

Optional campaign fields include `mode`, `cap`, UTC `checkpoint_at`, `target_at`, `deadline_at`, and `thresholds` in minutes. The coordinator enforces deadlines. The dashboard displays them. Defaults are `{"heartbeat":15,"replace":30,"diagnose":45,"escalate":60}`. The first pair monitors agent reports. The second pair measures active items from start, a forward step or a passed check. Repeated reports do not count. Review long jobs at known milestones before intervention.

## Data format

```json
{
 "campaign": {"title": "Spring clean-up", "started_at": "2030-01-31T16:00:00Z"},
 "repos": {
  "trail-map": {"label": "Trail map site", "order": 0, "now": "Measuring load time", "updated_at": "2030-01-31T16:20:00Z"}
 },
 "items": {
  "TM2": {
   "repo": "trail-map", "title": "Load the map in under two seconds", "size": "L", "weight": 8,
   "status": "in_progress", "agent": "builder", "effort": "medium", "reviewer": "", "prs": [],
   "ask": "", "note": "", "depends_on": [], "updated_at": "2030-01-31T16:20:00Z",
   "checks": {
    "1": {"text": "Load time measured on the old page", "done": true, "at": "2030-01-31T16:20:00Z", "evidence": "https://example.com/trail-map/pull/12"},
    "2": {"text": "Tiles come from a cache", "done": false, "steps": [{"at": "2030-01-31T16:15:00Z", "to": 0.25}]}
   }
  }
 },
 "agents": {
  "trail-build-1": {"repo": "trail-map", "role": "builder", "item": "TM2", "doing": "Tile cache", "model": "Large model", "effort": "medium", "started_at": "2030-01-31T16:05:00Z", "updated_at": "2030-01-31T16:20:00Z"}
 },
 "usage": {
  "window": {"label": "5-hour limit", "unit": "%", "order": 0, "resets_at": "2030-01-31T21:00:00Z", "readings": [{"at": "2030-01-31T16:00:00Z", "value": 4}, {"at": "2030-01-31T16:30:00Z", "value": 11}]}
 },
 "log": [{"at": "2030-01-31T16:20:00Z", "repo": "trail-map", "text": "Old page measured: 5.8 seconds", "link": ""}]
}
```

- **Status:** `todo`, `in_progress`, `in_review`, `merged_shared` (merged, waiting for the second check), `needs_user`, `blocked`, `done`. With `needs_user` or `blocked`, say in `ask` what is needed.
- **Work done before the start:** set `"baseline": true` on the check or item, and leave out the time. It then counts from the first point of the chart.
- **Optional campaign fields:** `note` (shown under the counts), `as_of` (freezes the clock), `report_minutes` (repo freshness, default 45 minutes).
- **Usage:** readings only ever come from a real display or report. A lower value than the one before counts as a reset, and that stretch shows no bar. After a reset, record the first reading as soon as you can.
- **Links** must start with `https://`. Pull requests, issues and test runs on the common hosts get a short label.

## How an agent updates the board

```
python3 board.py agent trail-build-1 --repo trail-map --role builder --item TM2 --doing "Tile cache" --model "Large model" --effort medium
python3 board.py set TM2 --agent trail-build-1
python3 board.py step TM2 2 0.25                      # started. 0.5 built, 0.75 tested and waiting
python3 board.py now trail-map "Building the tile cache"
python3 board.py set TM2 --status in_review --reviewer "separate agent" --pr https://example.com/trail-map/pull/12
python3 board.py pass TM2 2 --evidence https://example.com/trail-map/pull/12
python3 board.py log trail-map "Tile cache reviewed and merged" --link https://example.com/trail-map/pull/12
python3 board.py agent trail-build-1 --stop
python3 board.py set TM2 --status merged_shared
```

The coordinator also runs:

```
python3 board.py usage window 47 --label "5-hour limit" --unit % --resets-at 2030-01-31T21:00:00Z
python3 board.py verify TM2 --commit "$MERGE_SHA" --merge "$MERGE_URL" --tests "$TEST_URL" --review "$APPROVAL_URL"
python3 board.py summary         # text for the regular update; shows items in review with nobody on them
```

Rules:
1. Write only your own repo's entries.
2. Report when anything starts, goes to review, merges, blocks or stops, and at least every 15 minutes while working. Run the `agent` command again to say you are still there. It also counts as a report for the repo.
3. Tick a check only with evidence, at the time it really passed (`--at`).
4. Only the coordinator verifies. Never change a title, a weight or a check's text to make a number move.
5. True statements in plain words. No passwords, keys or private content.

The commands take turns through a lock file, so several agents on one shared folder can use them at once. Agents on separate machines need a shared folder, a live database, or a status file each that the coordinator loads.

## Integration, audit and recovery

Set `risk` to `standard` (default) or `high` in the inventory. The coordinator checks the actual PR, approvals and local tests against the integrated change. Supply the full 40- or 64-character commit ID and HTTPS evidence URLs. Use an authorized private evidence store for local logs. The CLI checks the record and distinct IDs. It cannot authenticate an identity or verify a remote result.

`verify` requires `merged_shared`, completed dependencies, a PR, builder and independent reviewer IDs, and evidence for every check. For high risk add `--second-reviewer NAME --second-review URL` for a distinct second approval. The command records `verification` with `commit`, `merge`, `tests`, `review` and optional `second_reviewer` and `second_review`. Pre-existing baseline items still need check evidence. Local integration can proceed while hosted CI runs.

If a result fails, run `python3 board.py reopen TM2 --reason "Integration test failed"`. This archives the previous generation in `history`, blocks affected dependents, clears their current evidence and withdraws any campaign audit. Resume with `set` after diagnosis. Obtain new evidence and reviews. Use `reopen` whenever an audited revision changes.

Before declaring 100%, a fresh auditor must check the original scope, all integrated revisions, remaining limitations and green hosted CI on the exact final candidates. Use a new auditor after a regression. Repeat `--green REPO=URL` for each repo. Replace the shell variables below with the actual report and green run links.

```sh
python3 board.py agent audit-1 --role auditor
python3 board.py audit --auditor audit-1 --report "$REPORT_URL" --green "trail-map=$GREEN_RUN_URL"
python3 board.py agent audit-1 --stop
python3 board.py agent hub --stop
python3 board.py finish
```

The audit records a digest of the item inventory. Validation detects changes to that inventory. Stop all agents before freezing. If remaining work needs only the user, `finish` may freeze a partial snapshot with explicit asks. A subsequent successful operational update resumes the clock. A snapshot alone never certifies completion.

## Live database

Replace `source.js`. It has one job: call `onData` with the whole board, in the format above, each time something changes, and `onWarning` with a sentence when the connection is lost. Collections may be lists of records with an `id` or objects keyed by id.

For a document database whose collections offer `onSnapshot`:

```js
window.CAMPAIGN_SOURCE = {
  async subscribe(onData, onWarning) {
    const db = await connectToYourDatabase();   // depends on your host
    const board = {}, names = ['campaign', 'repos', 'items', 'agents', 'usage', 'log'];
    const send = () => names.every(n => board[n]) &&
      onData({ ...board, campaign: board.campaign[0] || {} });
    for (const n of names)
      db.collection(n).onSnapshot(
        s => { board[n] = s.docs.map(d => ({ id: d.id, ...d.data() })); send(); },
        () => onWarning('The live connection stopped. Reload the page to see new updates.'));
  }
};
```

For a web address that returns the board as JSON:

```js
window.CAMPAIGN_SOURCE = {
  subscribe(onData, onWarning) {
    const load = () => fetch('/board.json', { cache: 'no-store' })
      .then(r => r.json()).then(onData)
      .catch(() => onWarning('The board can’t be reached, so this may be out of date.'));
    load(); setInterval(load, 15000);
  }
};
```

Let the user read and only the agents write. Have agents read a record before they change it and send its version with the write, so that two agents don't overwrite each other. Keep the page private: it names repos, plans and problems.

## Layout and style, for rebuilding it without the files

- Full-width bands that alternate between a pale tint and a plain page colour, content at most 1240 px wide.
- Light: tint `#dff1f7`, page `#ffffff`, ink `#06222e`, soft `#c4e1eb`, muted text `#3c6473`, accent `#d1005a`. Dark: tint `#06222e`, page `#0a2b39`, ink `#dff1f7`, soft `#0f3646`, muted `#93bccb`, accent `#ff5c9b`. The accent means active, or late.
- **First band:** left, the title, the percentage at up to 150 px and the counts. Right, one row per repo: name, bar, percent. Bar length follows the repo's total weight, block width the item's weight. Finished is solid ink, active is outlined and part-filled in the accent, needs you has an ink outline, blocked is striped, to do is soft. Pressing a block opens that item.
- **Second band:** a wide left column with the percent chart and the usage chart on the same time axis, and a narrow right column with usage so far and what moved the number. Under both, a grid of repos, each with a small line.
- **Third band:** agents at work, one row each: role and repo, task, model and effort, start or silence. Under it, two columns: being worked on, and needs you or blocked.
- **Fourth band:** every item by repo with four filter buttons. Each item unfolds to its checks. **Last band:** latest updates.
- On a phone everything becomes one column, in the same order.

## Exploration walkthrough

Copy all dashboard Python files, including `explore.py`. Run these commands in the private board folder. Assume an eligible item A, at least three slots, and a coordinator named J. Replace sample SHAs and links with real evidence. Inspect the harness revision, workload and correctness thresholds before starting. Fix the units and min/max direction for this item.

```sh
python3 board.py set A --status in_progress --agent W
python3 board.py agent J --role coordinator
python3 board.py agent W --role builder --item A
python3 board.py agent X --role builder --item A
python3 board.py explore A --metric 'peak MiB' --direction min \
  --harness https://example.org/plan/1 --constraints 'All fixtures must pass unchanged' \
  --score 100 --commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --judge J --evidence https://example.org/run/1
python3 board.py attempt A one --worker W --branch try/one --target 95
python3 board.py attempt A two --worker X --branch try/two --target 80
python3 board.py checkpoint A one --score 92 --tokens 5000 \
  --commit bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb --judge J --evidence https://example.org/run/2
python3 board.py referee A two --judge J --calibrated yes --repeating yes \
  --reason 'Three cache sweeps after baseline calibration, same design and score'
python3 board.py watch
```

Watch exits 2 while alerts are active. A registered, active coordinator, lead or reviewer who did no building on the item records both gates. Any no recommends resume. A new best clears that attempt's pending reset. The referee can reassess before intervention. The host must confirm that X is stopped before releasing its slot.

```sh
python3 board.py retire A two
python3 board.py agent X --stop
python3 board.py agent Y --role builder --item A
python3 board.py attempt A three --worker Y --branch try/three --fresh-from two
python3 board.py handoff A three
```

Give Y only the printed JSON, applicable instructions and a clean snapshot of the named seed. Keep private notes, chat, old worktrees and the board outside that workspace. Each attempt pins its starting revision. Later improvements seed future attempts. Preserve reachable commits in the repository. A tie retains the first result. Use positive incremental measured tokens per checkpoint across all attempts, including unsuccessful work since the preceding measurement. Omit the flag if unknown. Efficiency covers recorded intervals only and disappears for incomplete measurements.

After stopping workers, retire every open attempt and update agent status before moving to review. Recheck the winner against current integration. Competing builders cannot approve it. A change in evaluation rules or owner requires reopening, which archives the search and invalidates dependent evidence. The board serializes writes and checks declared identities. The host must enforce workspace separation and inspect the evidence, including that each SHA passed the same fixed harness.

## Lean Beam telemetry

For Lean proof work, pass Auto (default), Off or Required in each worker brief. Have the coordinator record actual worker reports from the dashboard directory. Examples for an existing item TM1 follow.

```sh
python3 board.py beam TM1 lemmaA_1 auto beam verified 12.5 --search
python3 board.py beam TM1 lemmaB_1 off direct failed 8
python3 board.py beam TM1 lemmaC_1 auto fallback verified 16 --reason "sync timeout"
python3 board.py beam TM1 lemmaD_1 required blocked blocked 2 --reason "missing toolchain"
```

Use a campaign-wide run ID starting with a letter followed by letters, digits, underscores or hyphens (96 characters maximum). Replay identical reports safely. Use a new ID for a new theorem attempt. Record measured wall seconds including setup, exploration and final checking. Mark verified only after independent checking. Use direct for Auto one-pass proofs or Off, beam for successful Beam interaction even if the proof later fails, and --used for Beam interaction before fallback or blockage. Use --search only when branching actually occurred. Keep reasons short and free of sensitive data.

The CLI writes campaign.beam_runs keyed by run ID under the board lock. The panel appears with the first report. Usage counts attempts with successful Beam interaction. Auto fallback frequency divides fallbacks by Auto attempts that tried Beam. Verification and median seconds exclude blocked attempts. Total seconds include blockers and sum overlapping workers separately. These observations neither advance acceptance checks nor establish causal speedups.
