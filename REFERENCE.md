# Dashboard reference

## Files

| File | What it does |
|---|---|
| `dashboard/index.html` | The page: layout, style and lists |
| `dashboard/pace.js` | Percent done over time, stalls, what moved it, the line per repo |
| `dashboard/burn.js` | Usage per hour, usage so far, agents at work |
| `dashboard/source.js` | Where the data comes from. Replace this one file to go live |
| `dashboard/data.json` | The record. Holds made-up sample data now |
| `dashboard/data.js` | The same data in a form the page can read from a folder. Written by `board.py` |
| `dashboard/board.py` | Commands that update the board. Python 3.9 or newer, nothing to install |

Open `dashboard/index.html` in a browser. It reads the data again every 30 seconds, so an open page follows along.

## Start your own board

```
cd dashboard
rm data.json data.js
python3 board.py init "Spring clean-up"
```

Add repos and items to `data.json` (format below), then run `python3 board.py validate` and `python3 board.py build`.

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
- **Optional campaign fields:** `note` (shown under the counts), `as_of` (freezes the clock), `report_minutes` and `agent_stale_minutes` (both 45 unless set).
- **Usage:** readings only ever come from a real display or report. A lower value than the one before counts as a reset, and that stretch shows no bar. After a reset, record the first reading as soon as you can.
- **Links** must start with `https://`. Pull requests, issues and test runs on the common hosts get a short label.

## How an agent updates the board

```
python3 board.py agent trail-build-1 --repo trail-map --role builder --item TM2 --doing "Tile cache" --model "Large model" --effort medium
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
python3 board.py verify TM2       # after looking at the pull request, the review and the test run
python3 board.py summary         # text for the regular update; shows items in review with nobody on them
```

Rules:
1. Write only your own repo's entries.
2. Report when anything starts, goes to review, merges, blocks or stops, and at least every 15 minutes while working. Run the `agent` command again to say you are still there. It also counts as a report for the repo.
3. Tick a check only with evidence, at the time it really passed (`--at`).
4. Only the coordinator verifies. Never change a title, a weight or a check's text to make a number move.
5. True statements in plain words. No passwords, keys or private content.

The commands take turns through a lock file, so several agents on one shared folder can use them at once. Agents on separate machines need a shared folder, a live database, or a status file each that the coordinator loads.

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
