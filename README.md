# Agent campaign v1.1

[![Campaign checks](https://github.com/bkrishnamachari/agent-campaign-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/bkrishnamachari/agent-campaign-skill/actions/workflows/ci.yml)

Give an agent a backlog across one or several repositories. The [skill](SKILL.md) explains how to divide the work, obtain independent reviews, recover from interruptions and show which claims have evidence. The [dashboard](dashboard/) works from a folder and needs no server.

## Start a campaign

1. Install this directory as `agent-campaign` in your tool's skills folder, or give the agent [SKILL.md](SKILL.md) and access to the dashboard files.
2. Supply the list, constraints and priorities. Choose **light** for one small repo (two concurrent agents) or **full** for multiple workstreams (six total by default). Lower the cap if your platform has fewer slots.
3. Open `dashboard/index.html` to explore the sample. For real work, follow the [private board setup](REFERENCE.md#start-your-own-board). Keep campaign records outside public repositories.

> Run a light campaign on issues 12–16. Use two slots. Review the migration as high risk. Report after two hours and keep going. Aim to finish today. Leave the main merge to me.

A checkpoint means report and continue. A target guides planning. A hard deadline means save state and stop by that time.

## What changed in v1.1

- **Watch for stalls.** An external scheduler can run `python3 board.py watch` every five minutes. It checks the coordinator too. Silence prompts inspection at 15 minutes and recovery at 30. No measurable progress prompts diagnosis at 45 minutes and escalation at 60. All four are configurable.
- **Use capacity where it helps.** One global cap includes leads, builders, reviewers and the coordinator. The summary suggests unassigned reviews and ready work that unlocks dependencies. Rebalance as results, usage and bottlenecks change.
- **Review according to risk.** Ordinary changes require one independent approval. High-risk work requires two. Repeat review when changes affect earlier conclusions.
- **Keep integration fast.** Reviewed changes can land on the shared branch after local tests pass while hosted CI runs, subject to repository rules. A failure reopens affected work. Green hosted CI is required for the final candidate before merging to main.
- **Recover without losing history.** Reopening an item invalidates its evidence and affected dependents. The chart preserves prior results and shows the drop.
- **Verify the whole campaign.** An item needs review, test and merge evidence. Overall progress stays below 100% until a fresh auditor checks the original request against the integrated result and the coordinator records the report and green runs for every repo.

The CLI validates records offline. The coordinator must inspect the linked evidence and identities. Scheduling, alert delivery and agent restarts require a host that supports them. Without that support, monitoring runs only while the agent is active.

## Dashboard

The board shows weighted progress, work in progress, usage, stalled items, occupied slots, audit status, dependencies and evidence. Open the sample locally in light or dark mode. The latest successful [CI runs](https://github.com/bkrishnamachari/agent-campaign-skill/actions/workflows/ci.yml) include desktop and mobile screenshots in the **dashboard-previews** artifact.

<details>
<summary>Original layout examples with fictional data (before v1.1)</summary>

![Original light dashboard](pictures/dashboard-light.png)

[Original dark dashboard](pictures/dashboard-dark.png)
</details>

Remove the Google Fonts link in `index.html` for a fully offline page.

## Test

Python 3.9+ runs the CLI and unit tests with the standard library. Browser checks additionally use Playwright.

```sh
python3 -m unittest discover -s tests -v
python3 dashboard/board.py validate
python3 -m pip install playwright==1.55.0
python3 -m playwright install chromium
python3 tests/browser.py
```

[MIT license](LICENSE)
