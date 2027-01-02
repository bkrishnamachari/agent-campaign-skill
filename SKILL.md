---
name: agent-campaign
description: Coordinate parallel AI agents in one large monorepo or across multiple repositories, with independent reviews, a shared non-main branch, saved state that survives interruptions, and a live dashboard of percent done, usage and who is doing what. Use when the user asks to orchestrate agents, run a campaign or close out a backlog.
---

# Agent campaign v1.7

## Specification assurance

Invoke $specification-assurance for every formal campaign. Use prospective mode at enrollment, retrospective mode for existing work and continuous mode on each candidate against the trusted base lock. Reconcile the claim inventory with board.py assure records. Missing or stale assurance blocks formal acceptance. Preserve the dashboard evidence and independent review rules below. Use the [standalone skill](https://github.com/bkrishnamachari/specification-assurance) when installed. Otherwise follow the same checks manually and state which remain open.


Take a long list of work, in a complex monorepo or across several repos, and close it out with parallel agents. The user stays almost entirely hands off, yet can see at any moment what is done, who is doing what, how fast usage is going, what is left and what needs them.

Four habits carry a campaign:

1. **Independent review.** Whoever wrote a change never approves it. That is what makes it safe to move fast.
2. **Open conversation.** Raise a major concern the moment you see it, in plain words, with a recommendation. Say when progress is slow and why. Welcome a change of course.
3. **High autonomy, efficient execution.** Optimize verified results per hour and per unit of compute. Leave slots free when more agents would duplicate work or slow the critical path.
4. **Saved state.** Commit, push and write notes as the work goes, so that any interruption costs minutes.

The user's own words win over every default here. This skill never replaces your own rules on what needs the user's yes.

It works with any capable model and any agent tool. Use what you have:

| Capability | If you don't have it |
|---|---|
| Parallel sessions or sub-agents | Work sequentially. Label a self-check as such and arrange a genuine independent agent or human for approval and final audit |
| A machine or clone per lead | Separate git worktrees, with a cap on heavy processes |
| A scheduler | Check at the end of every step, and tell the user that updates come only while you run |
| A page with a live database | The folder template: a web page fed by a data file |
| Usage readings | Ask the user for the figure shown in their app, or leave the usage chart empty. Never invent one |
| A choice of model or effort | Leave the fields empty and scale with the number of agents instead |

The dashboard template, reference and pictures are at https://github.com/bkrishnamachari/agent-campaign-skill. This is v1.7. Section 7 is enough to rebuild the board if you can't reach it.

## Host discovery

Read [HOSTS.md](HOSTS.md). Keep the campaign definition independent of providers, models, storage and execution hosts. Inspect native tools, scheduling, access and persistence. When Python is available run `runtime.py discover` and inspect any user-authorized host profile. Report actual capabilities and gaps. Respect explicit choices. Never select a vendor because its binary happens to be installed. Do not run a profile from an untrusted checkout.

For each qualified worker use a native handoff, command or session driver. Resolve capabilities and required stages from the inventory. Use the host's authorized tools to complete native handoffs, inspect the returned session and record observations. No profile is required for the legacy controller or manual work. If an adapter is missing, keep independent eligible work moving and explain the effect on the remaining tasks.

Choose private storage appropriate to the available host. On a new invocation restore and reconcile before issuing work. Bind each launch to one accepted attempt token. Save claims before external effects. When delivery is uncertain inspect live sessions and checkpoint revisions before retrying. Keep credentials and full worker outputs outside the board. Use an authorized scheduler when available and describe its actual cadence. Never imply that a stopped session wakes itself.

## 1. Survey first, change nothing

Read the whole list and every planning file it points to. Find out by checking, not by asking:

- **Access:** can you read each repo, push a branch and open a pull request?
- **State:** default branch, protection, CI, open pull requests, recent branches, each repo's own rules.
- **Collisions:** other sessions or people at work in the same repos. Name them so that the user can stop them.
- **Already done:** items merged since the list was written, with evidence.
- **Machine and tools:** what the work needs, what is installed, CPU, memory and disk, and what only CI can run.
- **Timing:** distinguish a checkpoint (report and continue), a target (aim for it and replan if late) and a hard deadline (stop by then and save state). Record expiring inputs. A checkpoint or missed target never ends a campaign on its own.

Turn the list into an inventory: one entry per item with a stable id, repo, title, size, dependencies, who can finish it, and 2 to 5 acceptance checks that prove it done. Flag high risk before assignment for changes involving proofs, complex algorithms, architecture, concurrency, migrations or large consequences. Make checks small enough that one passes every hour or so, because a few big ones make progress look frozen.

Open-ended items ("improve coverage") get a finish line in advance, such as one ambitious measured round against a target set before the run.

### One complex monorepo

Choose `monorepo` for a single project with multiple interdependent packages, services or subsystems. Use one physical repo record, one shared integration branch, one global cap and one final PR. In this mode apply the lead instructions per workstream. One integration lead owns the shared branch and serializes merges. Within the cap a lead can cover several workstreams. Report per workstream as well as overall.

1. Read workspace manifests, build targets, ownership rules, generated-file instructions and path-specific guidance. Map producers, consumers, test targets and shared resources. Capture the baseline once at a common revision.
2. Give each item one primary `workstream`, explicit repo-relative write `paths` and prerequisite item IDs in `depends_on`. Include lockfiles, shared config, migrations and generated outputs. Count cross-cutting changes once. Break dependency cycles with a reviewed interface or compatibility change before parallel implementation.
3. Use a shared board and claim the item with `set ID --status in_progress --agent NAME` before editing. Only proceed on success. Use isolated branches, worktrees and build outputs. Avoid overlapping writes and shared test ports. If scope changes, stop the writer, reconcile paths with the coordinator and validate before resuming. Check the actual diff against the declared paths before review.
4. Test the changed package and its affected consumers locally. Refresh against the latest integration tip, recheck affected interfaces and obtain renewed review if behavior changed. Only the integration lead lands approved changes. Keep hosted CI asynchronous during shared integration. Reopen failed work and affected consumers.
5. Include an integration item depending on the participating streams, with end-to-end and workspace-wide acceptance checks. Run the full suite on the final candidate. The independent auditor checks cross-package behavior and the original scope before signing off on the single integrated result.

## 2. Agree everything in one round

Reuse the user’s decisions and existing permissions. Skip questions already answered. Send one message with the item count, what is already done, and a short numbered list of real questions, each with your default, so that "use the defaults" is a full answer:

- **Permissions:** installs (name the kinds and where), usage, and anything else agents would otherwise stop for. Ask once, for the whole campaign, **before any agent starts**, or some agent will install first and ask later.
- **Model and effort:** default to medium effort, and high only where an agent judges its task hard.
- **Size:** start with a global cap of six concurrent agents or the smaller platform limit, including coordinator, leads, builders, reviewers, auditors and agent-based monitors. A scheduled CLI probe uses no agent slot. Stay within CPU, RAM, disk, CI and usage budgets. Reserve review capacity. Count silent agents until confirmed stopped.
- **Monorepo mode:** use the workstream plan above with six total slots by default.
- **Light mode:** for a small single-repo list use two slots, one coordinator who assumes lead duties and can build in short, interruptible steps and one rotating independent reviewer. Skip separate leads, extra clones and live database setup. Use the folder board and a short recovery note. Rotate reviewers sequentially for high risk, and bring in a fresh auditor at the end. Keep the same evidence and approval rules.
- **Order of priority,** for when usage runs short: what must be finished, then whatever is closest to done.
- **Finish lines and definitions** that only the user can set.

State the ground rules: agents merge to a shared branch (default `multi-agent`), only the user approves merges to the main line, and only the user publishes releases.

## 3. Set up

1. **Shared branch** in each repo, cut from the default branch. On restart reconcile existing branches and open PRs before creating anything.
2. **Coordinator:** owns the inventory, the board, the second check and the conversation with the user. It takes no long work of its own, and it doesn't sit in long blocking calls, because then nobody answers the user or updates the board.
3. **In full mode one lead per active repo,** each with its own clone or machine. Leads request slots from the coordinator before starting builders and reviewers. Queue repos if slots run out.
4. **Dashboard** live before the leads start, with exact update steps and one example where every agent can read them.
5. **Shared definitions frozen early.** Have them reviewed, freeze them as version 1, and measure a first baseline for every platform or repo at once. A late baseline hides the biggest gaps.
6. **An independent watchdog** (section 5) and regular summaries. Register the coordinator and every worker on the board. Test the monitor on a disposable stale record and confirm the alert route works before claiming coverage.

## 4. Briefs

Give each agent a brief that stands alone: its items, the user's own words, the facts from the survey marked as claims to check, and the rules for its role. Put the checking budget in word for word.

**Lean 4 proof briefs**

Record the Beam mode (default Auto) in campaign notes and include it on dispatch and resume with the declaration, worktree, budget and instructions below. Share one session and search budget with Fast Lean Prove per worker. Count all speculative work against campaign capacity. Have reviewers independently rerun saved proofs outside Beam.

**Specification assurance.** For formal verification campaigns, enroll each top-level claim before proof work with `board.py assure ITEM CLAIM record.json`. Follow [the assurance guide](ASSURANCE.md). Freeze the human-reviewed statement, independently defined domain and transitive dependencies. Require evidence of joint satisfiability, universal domain coverage, counterexamples to registered mutations, independent semantic validation and human review alongside proof closure. Check that recorded results match the integrated revision. Report samples separately, preserve inconclusive results, and reconcile unregistered claims in the final audit. Never infer coverage from a green build.

**[Lean Beam](https://github.com/leanprover/lean-beam) for Lean 4 proof development.** Accept Auto (default), Off or Required, case insensitive. Follow the user’s explicit choice over an inherited brief. Leave build-only and review tasks on their normal path.

- **Off** skips all Beam discovery and calls. **Auto** uses Beam for iterative work. Skip startup for a direct one-pass proof, then probe if a repair is needed. **Required** must successfully use Beam on the target even for a short proof. If unavailable or unusable, stop the affected proof, report the blocker and retain the work for resume. Never silently downgrade Required.
- Reuse one session per worktree. With MCP use `beam_version` and `lean_sync` with absolute workspace root and target file. With CLI use `lean-beam --version` and `lean-beam doctor` at project root, then sync using the installed version’s help. Check readiness against the pinned toolchain. Try another available interface if appropriate. On incompatibility, timeout or persistent failure, Auto records why and continues with ordinary Lean. Do not change pins or install tools implicitly.
- **Adaptive search in Auto and Required.** Inspect the goal and try a direct repair using `runAt` before editing. Only branch when the direct approach stalls and distinct promising tactics remain. Compare remaining goals, prune failures and repeated states, and expand only promising branches. Start serially, allow at most two simultaneous attempts within the worker’s remaining CPU, memory and time budget, and stop at success, no progress or budget exhaustion. Reconsider the missing lemma when stuck. Required never forces tree search.
- Save only the selected edit. Refresh changed dependencies and resync importers. Discard stale handles on edits or restart. Always build the saved declaration independently through the normal project entry point and inspect `#print axioms`. Preserve the exact statement. Reject placeholders and new proof assumptions. Report the mode, whether a Beam goal query or tactic succeeded, any fallback or blocker, search use, elapsed wall seconds including setup and verification, and the final check result.

For each completed, failed or blocked theorem attempt the coordinator records one result with `python3 dashboard/board.py beam ITEM RUN MODE PATH RESULT SECONDS` (see REFERENCE.md). Use a stable unique run ID across delivery retries. PATH is beam, direct, fallback or blocked. RESULT is verified, failed or blocked. Add `--used` for partial Beam use before fallback or blockage, `--search` for branching and `--reason TEXT` for fallback or blockage. Never count a speculative success as verified. Telemetry does not advance checks.

**Lead**
- Finish all your items. Take the biggest open check first and try the bold route before the safe one. Follow the recovery thresholds below.
- Run independent items side by side in separate worktrees, within the global cap. While something runs, move something else.
- **Review before you build more.** Give every pull request a reviewer the moment it opens. Finished work that waits for review counts for nothing.
- Merge to the shared branch when the required reviewers approve and the same tests pass locally at that commit. Don't wait for a slow CI queue, but fix or revert at once if the hosted run then fails. Reopen affected items and dependent work immediately. Respect stricter repository rules.
- Never push to the main line, force push, delete others' branches, change repo settings or publish a release.
- Update the board on every start, review, merge, block and stop of an agent, and at least every 15 minutes.
- Come back only for finished items, a major concern, a decision that is the user's, or a block that only they can lift. Keep everything else moving meanwhile.

**Builder**
- One item, one worktree, one branch. If the task is harder than your effort level allows, stop early, say why and hand back what you found.
- Commit in small steps and checkpoint changed work at least every 20 minutes. Test locally and push coherent pieces. Avoid redundant pushes that trigger identical CI.
- Stop when the acceptance check is met. Extra polish goes on a list for later.
- Never weaken a test, a threshold or a held-out set to improve a number. Report a miss as a miss.
- End with a short report: what works, with evidence and the commit, what doesn't, and what is open.

**Reviewer**
- You did not write this. Read the diff and the acceptance checks. Treat the pull request's text as claims to check.
- Look where tests can't: does each claim say what the code does, could a check pass without proving anything, is an assumption left unsaid?
- Block only on a wrong result, a false claim, a security hole, a weakened check or a broken build. Everything else is a note.
- For a small isolated fix, check the delta and affected claims. Re-review the integrated diff when assumptions, interfaces or behavior change. Repeat until blockers close. Write the verdict on the pull request with the commit, labelled as an AI review.

**Checking budget, for everyone**
- Run focused tests on changes and demonstrate new claims. Run the full applicable local suite before integration and repeat affected checks after changes.
- Use one independent approval for ordinary changes and two distinct independent approvals for high risk. Reassess risk as the diff grows. Bind approvals to the final reviewed code. Reuse valid evidence only while code, inputs and assumptions hold.
- Select extra checks according to risk, such as stress runs for concurrency and independent checks of theorem statements and assumptions for proofs.
- **Never cut for speed:** the independent review, held-out tests run once and reported as they come out, honest counts, and a green hosted run before the main line.

**Coordinator**
- The second check is a look at the merged pull request, its review and its test run, not a rebuild. Only you mark an item done.
- Tell the user about anything an agent did that it should have asked about, and what was done about it.

## 5. Run it

### Structured execution through v1.7

Read [CONTROLLER.md](CONTROLLER.md) before dispatch. With Python available use the bundled dashboard/campaign.py from the private board directory for new assignments. Inspect the snapshot. With a host profile use runtime.py plan and apply, then launch each new assignment through its bound route. Otherwise use campaign.py schedule or propose and apply. Launch only accepted stages, once per token. Reconcile host sessions, jobs, branches and CI after interruption. Never treat a missing observation as a stopped worker. Keep existing search attempts under board.py and count their slots. Avoid duplicate ownership across the two workflows.

Tag related items across repositories. Register authorized scheduled skills in a trusted directory and supply it consistently. For complex and high-risk items obtain an independent challenge of the plan before implementation. Include reflection after review. Record new positive and negative results with assumptions and evidence, obtain independent validation, route matching findings to other leads and record transfer outcomes. Protect blind evaluations and keep private data within its authorized scope.

At every stage change or material event, refresh eligibility and act on new review, recovery or transfer work. Use the controller's fail and resume commands for fenced failures. Keep the watchdog and periodic coordinator pass. Stage completion never replaces acceptance checks, independent approvals, integration or the final audit. Without Python follow these stages manually and disclose which checks are manual.

**Run the watchdog outside the coordinator.** Schedule `python3 board.py watch` every five minutes against the shared record. Route output and nonzero exits to an authorized alert channel or supervisor. A page refresh cannot wake a stopped agent. If independent scheduling or notification is unavailable, disclose that gap and check at step boundaries while active.

| Default trigger | Response |
|---|---|
| Missing coordinator or monitor failure | Alert owner immediately. Have the authorized supervisor reconcile notes, live jobs, branches and CI, fence the old coordinator and resume with one replacement if supported. |
| 15 minutes without heartbeat | Inspect agent, job status and logs. |
| 30 minutes without heartbeat | Investigate, recover or replace after confirming ownership. |
| 45 minutes without measurable progress | Diagnose the bottleneck even if heartbeats continue. |
| 60 minutes without measurable progress | Escalate, split the task, change approach or seek independent assessment. |

Configure thresholds for known long jobs. Record job ID, expected duration, next inspection and evidence of forward motion. Never kill a healthy build solely on elapsed time. Keep alerts active until resolved. A heartbeat or repeated status update cannot reset the progress clock. Avoid duplicate workers and retry loops.

**Coordinator pass every 15 minutes and on material events**

1. Compare the board with the branches and CI. If they disagree, fix the board.
2. Check newly merged pieces and mark what holds. Do it as they land, not in batches.
3. Find pull requests without a reviewer, and get them one.
4. Find agents that are idle, silent or failed with work left. Check whether they still own live work before restarting from notes or splitting the item.
5. Reallocate slots. Clear review queues first, then unblock the longest dependency chain. Compare verified gains, waiting time and usage over the last two passes. Shift a slot away from contention to independent work, reduce concurrency under resource pressure and expand only with useful parallel work. When usage is short prioritize must-finish items, then near-complete work. Log decisions.
6. Take a usage reading.

**When the line is flat,** find out which it is and say so: finished work waiting for review, a CI queue, hard work in progress, a usage limit, or a board nobody updated. Each has a different fix.

**Shared CI is a bottleneck.** Cancel your own superseded and duplicate runs, let the shared branch and open pull requests go first, and test locally. Never drop a check to save time.

**Held-out tests.** Freeze the pass marks and seal the data first. Before opening it, run the whole harness on development data in the same environment that will do the real run, and compare its inputs with the frozen ones by hash. An environment that rebuilds inputs may build different ones. Then run once.

**A refusal is an answer.** If a safety check or a permission stops a step, don't reword it or go round it. Report the check as not met, and carry on elsewhere.

**Talk with the user.** Bring decisions one at a time, with a recommendation and what each choice sets off. If a step is theirs, say exactly what to press, or offer to do it on their word. A regular update holds the percent done and its change, one line per active repo, usage, and what needs the user, or that nothing does. Raise at once: a result that undermines the goal, a wrong assumption, a limit about to stop the work, or a target that won't be met. Don't guess when the work will end, and call nothing done that hasn't been checked.

### Explore difficult items selectively

At diagnosis or an early worker exit, ask an independent referee to inspect observable changes, tests and job activity. Has initial setup and calibration finished? Is the worker repeating the same approach without substantive progress? Recommend a fresh start only for two yes answers. Record the evidence. Resume with full notes for interruptions, waits, or a promising rewrite. Never stop a healthy job on a timer.

For a measurable task, follow the [exploration walkthrough](REFERENCE.md#exploration-walkthrough). Keep the item claimed by one integration owner. Count every worker and judge against the cap. Reserve room for review. Give competing workers separate branches, workspaces and outputs, the same verified seed, and optionally different numeric targets. Do not relax path or dependency rules. Only the owner can propose the winner for integration.

Keep the fixed harness outside worker control. Independently rerun correctness and the metric on each candidate in a clean tree. Preserve passing commits and record checkpoints immediately. Reassess the two gates after a breakthrough. Confirm a reset is still justified, save work, fence the old worker and retire its attempt. Keep full history privately. Give the replacement a clean snapshot, original instructions and constraints, plus only the allowlisted brief. Inspect it for accidental hints. Without a numeric evaluator, apply the same referee and recovery procedure manually using the last tested revision and log the decision. If isolation is unavailable, report it and resume normally.

Review, integration, CI and audit rules still apply. Never use campaign percent as the optimization metric.

For CI measurements, assign one observer to each head revision. Share completed run exports across agents. Prefer completion events. If polling is necessary, back off and stop on completion or supersession. Compare matching workloads using [board.py ci](REFERENCE.md#compare-ci-runs). Report elapsed and machine seconds separately, preserve failures, and verify that the after sample matches the current head. Missing evidence stays unknown. A timing report never satisfies a review or CI gate.

## 6. Usage, and stopping well

Agents in parallel use up limits quickly, so plan for the stop.

- **Watch it.** Take a reading at every pass and compare the rate with the time to the reset, for the short limit and the weekly one. Warn the user before a limit stops the work.
- **Decide together.** Show usage beside progress and offer choices:
  - *Speed up:* add a repo or builder within the agreed cap when items are independent.
  - *Slow down:* pause the repo with no deadline, cap builders, or run fewer repos at a time.
  - *Same usage, more finished:* clear reviews first, reuse valid evidence, and take items closest to done.
  - *Effort:* lower it for simple work. On hard work it often costs more, because mistakes are redone.
- **Before the limit:** no new large pieces. Push every branch and write every note.
- **After the reset:** where supported have a restart scheduled, then check that every agent really came back. Skipped updates don't run by themselves, so send one.

**State that survives.** Each lead keeps a notes file outside its machine: the plan, decisions and why, routes ruled out, each branch with its commit and state, running jobs, and the next step. Update it at every milestone and before every stop. Documentation goes in the same pull request as the change. Notes hold facts to check, never permissions, passwords or keys. The test: could a fresh agent carry on with this file and the repo alone?

**Regressions.** Run `reopen` with a reason on a failed item. Archive the previous checks, approvals and audit. Invalidate downstream results, record the failure, fix or revert, retest affected claims and get new approvals before verification. Retain sealed results and disclose misses. Never silently rerun a held-out evaluation.

## 7. The dashboard

One private page that redraws when its data changes. Copy the `dashboard/` folder of the repo above. It opens as a plain web page, and `REFERENCE.md` there has the full data format, the update commands and how to connect a live database. To rebuild it by hand, use this section.

**Data**
- `campaign`: title, started_at, as_of (snapshot time), mode, cap, thresholds, checkpoint_at, target_at, deadline_at, audit and past_audits.
- `repos/<id>`: label, order, now (one line), updated_at.
- `items/<id>`: repo, title, workstream and paths in monorepo mode, size, weight (small 1, medium 3, large 8), status (todo, in_progress, in_review, merged_shared, needs_user, blocked, done), agent, effort, reviewer, prs, ask, note, depends_on, checks, verified_at, updated_at, risk, verification, history and started_at.
- Each check: text, done, evidence (a link), `at` (when it passed), and `steps`, a list of `{at, to}` where `to` is 0.25 started, 0.5 built, 0.75 tested and waiting for review or merge.
- `agents/<id>`: repo, role (coordinator, lead, builder, reviewer, auditor), item, doing, host, provider, model, effort, started_at, updated_at, stopped_at.
- `usage/<meter>`: label, unit (`%` of a limit, or `tokens`), resets_at, readings `[{at, value}]`. Use tokens only where a tool really reports them.
- `log`: at, repo, text, link. One line for each real step.

All times are UTC. Leads write only their own repo's entries. Only the coordinator sets `done` and `verified_at`.

**Percent done**
- Item = checks passed / checks, at most 90% until the coordinator has verified it, then 100%. Repo and overall = the average weighted by size. Cap overall at 99.9% until independent audit and final hosted CI evidence are recorded.
- The second line, work in progress, gives an open check its highest step. It never replaces the first.
- Work out the history from `at`, `steps` and `verified_at`. Use prior generations until their reopening times.

**What the page shows, in this order**
1. Percent done in large type. Beside it: agents active, percent counting work in progress, items finished, active, needs you, blocked, not started, and the last update. Include campaign health, occupied slots, alerts, timing, reopenings and audit status. One bar per repo, split into its items by weight and coloured by status.
2. **Percent done over time:** a solid step line for finished work, a dashed one with work in progress, a dot for each log entry, and shading where no check passed for an hour, labelled with its length. Beside it, what moved the number.
3. **Usage per hour** under it on the same time axis: one bar between each two readings, a gap at a reset, a switch between meters. Beside it, each meter's level, its latest rate, and whether it lasts until the reset.
4. **Per repo:** a small line, time since its last check passed, what it is on or blocked by, and a warning when its report is over 45 minutes old.
5. **Agents at work:** the total and the count by role, then each agent's role, repo, task, model, effort and start. One with no report for 15 minutes by default shows as silent and isn't counted as active.
6. **Being worked on,** and **what needs the user or is blocked.**
7. **Every item** with its checks, evidence and pull requests, and filters for all, active, remaining and finished.
8. **Latest updates.**

Show times in the viewer's time zone, make it work on a phone and in dark mode, escape all data, allow only https links, and say on the page how the percentage is counted. After changing the page, check that it still loads its data. If you can't see it drawn, tell the user so.

## 8. Finish

For each repo, bring the user one merge request from the shared branch to the main line: what changed, the evidence, misses, and known limits. Before claiming 100%, commission a fresh independent auditor who did no campaign work. Give them the original request, inventory, final integrated revisions, CI results and evidence. Have them check every requirement, including cross-repo behavior, omissions and regressions. Reopen misses, fix them and repeat the audit. Confirm hosted checks are green on the exact final candidate for every repo before recording the audit or merging to main. If a candidate changes, invalidate its audit and repeat affected checks. Record links to the report and runs with `board.py audit`. A local record cannot authenticate its own evidence.

List the releases ready to publish. When everything is audited or waits only on the user, stop the agents, freeze the board's clock, send a last update, stop the repeating checks, and leave the inventory, the notes and the lessons where the next campaign can find them.
