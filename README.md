# Agent campaign v1.7

[![Campaign checks](https://github.com/bkrishnamachari/agent-campaign-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/bkrishnamachari/agent-campaign-skill/actions/workflows/ci.yml)

Give an agent a backlog across one or several repositories. The [skill](SKILL.md) explains how to divide the work, obtain independent reviews, recover from interruptions and show which claims have evidence. The [dashboard](dashboard/) works from a folder and needs no server.

## Run on your host

Use the same task inventory on a laptop, server, CI runner or hosted assistant. Choose workers by capability and stage, mix models and providers, and move the board through a private directory, Git or an HTTPS object. Run `python3 dashboard/runtime.py discover` to check local tools without starting a worker. See [host profiles and recovery](HOSTS.md) and the [example profile](examples/host.json).

## Campaign controller

Use the [controller guide](CONTROLLER.md) for structured work orders, crash recovery, validated positive and negative results, cross-repository transfer and automatically composed stages. The standard-library Python controller works alongside the dashboard. Scheduling agent sessions still requires a host.

## Start a campaign

1. Install this directory as `agent-campaign` in your tool's skills folder, or give the agent [SKILL.md](SKILL.md) and access to the dashboard files.
2. Supply the list, constraints and priorities. Choose **light** for one small repo (two concurrent agents), **monorepo** for one complex project, or **full** for several repositories (six total by default). Lower the cap if your platform has fewer slots.
3. Open `dashboard/index.html` to explore the sample. For real work, follow the [private board setup](REFERENCE.md#start-your-own-board). Keep campaign records outside public repositories.

> Run a light campaign on issues 12–16. Use two slots. Review the migration as high risk. Report after two hours and keep going. Aim to finish today. Leave the main merge to me.

A checkpoint means report and continue. A target guides planning. A hard deadline means save state and stop by that time.

## One large monorepo

> Run a monorepo campaign with six slots. Split the project into contracts, API, web, build and integration. Identify dependencies and shared files before assigning work. Keep one integration branch and show progress for each workstream.

An API and a web client can advance together once their shared contract is verified. Two changes that both edit the workspace lockfile must take turns. The board checks declared write paths and dependencies when work starts, even when agents claim work concurrently. Filter the dashboard by workstream to see its progress and inspect each item's paths.

Use the [five-workstream example](examples/monorepo.json) and [setup guide](REFERENCE.md#monorepo-mode). One repository gets one final integration PR and one set of hosted CI results covering the whole project.

## Explore a difficult item

> Try two independent approaches to reduce peak memory. Keep the same inputs and correctness tests. Start a fresh worker if an independent referee finds repeated tuning after calibration. Keep the best verified revision.

Use this optional workflow in any mode with a reproducible metric and enough slots. One owner integrates. Workers use separate branches and can pursue different numeric targets. A judge checks candidates against a fixed evaluation plan. The next attempt starts from the best passing commit, even if later attempts regress.

For an interruption, resume with full notes. For a plateau, export a [fresh brief](REFERENCE.md#exploration-walkthrough) without earlier speculation. The dashboard shows alternatives, referee decisions, fresh starts, best scores and gains per 1,000 tokens when usage is available. Scores never advance acceptance checks.

The coordinator or host runs evaluations, isolates workspaces and starts workers. The CLI records evidence and recommends resets. Existing boards work unchanged. Inspired by [NanoClimb](https://github.com/paradigmxyz/nanoclimb).

## Campaign controls

- **Watch for stalls.** An external scheduler can run `python3 board.py watch` every five minutes. It checks the coordinator too. Silence prompts inspection at 15 minutes and recovery at 30. No measurable progress prompts diagnosis at 45 minutes and escalation at 60. All four are configurable.
- **Use capacity where it helps.** One global cap includes leads, builders, reviewers and the coordinator. The summary suggests unassigned reviews and ready work that unlocks dependencies. Rebalance as results, usage and bottlenecks change.
- **Review according to risk.** Ordinary changes require one independent approval. High-risk work requires two. Repeat review when changes affect earlier conclusions.
- **Keep integration fast.** Reviewed changes can land on the shared branch after local tests pass while hosted CI runs, subject to repository rules. A failure reopens affected work. Green hosted CI is required for the final candidate before merging to main.
- **Recover without losing history.** Reopening an item invalidates its evidence and affected dependents. The chart preserves prior results and shows the drop.
- **Verify the whole campaign.** An item needs review, test and merge evidence. Overall progress stays below 100% until a fresh auditor checks the original request against the integrated result and the coordinator records the report and green runs for every repo.

The CLI validates records offline. The coordinator must inspect the linked evidence and identities. Scheduling, alert delivery and agent restarts require a host that supports them. Without that support, monitoring runs only while the agent is active.

## Measure CI

[Compare saved runs](REFERENCE.md#compare-ci-runs) with `board.py ci`. The dashboard shows elapsed and machine seconds before and after a change, links each sample to its revision and runs, and identifies the last job to finish. One observer collects results for all agents. The board reads them offline.

## Dashboard

The board shows weighted progress, work in progress, usage, stalled items, occupied slots, audit status, dependencies and evidence. Open the sample locally in light or dark mode. The latest successful [CI runs](https://github.com/bkrishnamachari/agent-campaign-skill/actions/workflows/ci.yml) include desktop and mobile screenshots in the **dashboard-previews** artifact.

![Campaign health, progress and usage on desktop](pictures/desktop.webp)

[Mobile dashboard in dark mode](pictures/mobile.webp)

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

## Acknowledgments

We adapted three ideas from [poteto’s Noodle](https://github.com/poteto/noodle) for the [Agent Campaign controller](CONTROLLER.md).

- **[Scheduling from a snapshot](https://github.com/poteto/noodle/blob/main/docs/concepts/scheduling.md).** Noodle gives its scheduler a snapshot of project state and validates the staged work orders it proposes. Agent Campaign checks assignments against dependencies, file ownership and available capacity before a host starts a worker.
- **[Reflection and shared memory](https://github.com/poteto/noodle/blob/main/docs/concepts/brain.md).** Noodle’s optional memory system captures lessons after a session. Agent Campaign records what worked and what failed, along with assumptions and evidence. An independent reviewer validates each finding before the controller suggests it to teams working on related tasks across repositories.
- **[Skills that declare when to run](https://github.com/poteto/noodle/blob/main/docs/concepts/skills.md).** Noodle’s `schedule` field lets a skill describe when it applies. Agent Campaign uses structured rules to match trusted skills to task types and tags and insert them at specific stages. Required reviews, CI checks and the final audit still apply.
