# Running a campaign on different hosts

Version 1.7 separates four responsibilities.

| Component | What it controls |
| --- | --- |
| campaign.py | Eligibility, dependencies, stage order, capacity, independence and evidence |
| adapters.py | Passing a brief to a worker and communicating with the session |
| runtime.py | Host discovery, worker selection, launch claims and recovery |
| stores.py | Saving and restoring a private board with conflict detection |

The board describes the work. A separate, private host profile describes the resources available to run it. A campaign may use a laptop, server, hosted assistant or CI job. No provider, model, scheduler or cloud account is required. The Python controller uses the standard library on Python 3.9+. Git storage and Git ancestry checks require Git.

## First run

Start with a [private board](REFERENCE.md#start-your-own-board) and the dashboard Python files. Keep each host profile outside the repositories workers can edit. Copy [examples/host.json](examples/host.json) there and replace the sample identities with distinct authorized people or sessions. The sample uses handoffs and starts no external program. Add entries for any custom stages. From the private board directory run

```sh
python3 runtime.py discover
python3 runtime.py --profile ../host.json discover
python3 runtime.py --profile ../host.json plan
python3 runtime.py --profile ../host.json apply
```

Discovery checks local executables, worker directories, required environment variable presence and a CI hint. The optional scheduler label is a declaration. Check authentication, licenses, usage budgets, native delegation tools, actual scheduler access and repository rights separately. A detected tool is never selected automatically. With no qualified workers, the plan stays empty. Use [manual coordination](SKILL.md) or the existing [controller](CONTROLLER.md) with separate independent review.

The plan lists eligible assignments. Inspect it before applying. The order of workers in the profile breaks ties among qualified workers. Use the same profile and trusted `--skills` directory throughout a run. Apply reserves slots and records the route, host identity and a unique token in data.json. It does not start work. Use runtime.py apply for runtime plans. Legacy campaign.py plans continue to work separately.

For each newly accepted token, prepare a private brief with the item, stage, relevant skill instructions, verified constraints, working directory and evidence requirements. Use the actual token from orders.json.

```sh
python3 runtime.py --profile ../host.json launch TOKEN brief.txt
python3 runtime.py --profile ../host.json recover
```

The runtime writes a claim under a lock before a launch. Multiple authorized launches may run concurrently from separate processes. Never put raw prompts, session credentials, or provider outputs into a public board. Only the brief digest and session metadata enter checkpoints. The CLI prints the response to the caller. Save private results as needed.

## Choosing adapters

Each worker has a stable unique identity. Optional `stages` and `repos` lists restrict assignments. An item's `requires` list must be a subset of the worker's `capabilities`. Omitted restrictions allow all stages and repos. Avoid aliases for the same agent. Independent approvals need distinct reviewers even if the providers differ.

**Native handoff.** Use `"adapter":"native"` for a host that supplies its own agent tools or for manual work. Launch returns the serialized request in output and records unknown status. The host passes it to the assigned worker once, then records verified observations. A native route alone does not establish tool access. For example, create an observation file containing `{"state":"live","session":"opaque-id"}` and run

```sh
python3 runtime.py --profile ../host.json record TOKEN observation.json
```

After inspecting the result, record completed with the same session ID. Never use a bearer token as an ID. The record command is also available to reconcile an uncertain external operation with independent evidence.

**One-shot command.** Select an installed CLI explicitly. This example combines two independent routes. Substitute authorized model IDs, isolated worktrees and the minimum required environment variables.

```json
{
  "host": "build-host",
  "workers": {
    "writer": {
      "preset": "codex", "provider": "OpenAI", "model": "MODEL_A",
      "stages": ["implement", "test", "reflect"], "cwd": "/work/writer", "env": ["HOME"]
    },
    "reader": {
      "preset": "claude", "provider": "Anthropic", "model": "MODEL_B",
      "stages": ["review"], "cwd": "/work/reviewer", "env": ["HOME"]
    }
  }
}
```

The optional presets are [claude](https://code.claude.com/docs/en/cli-reference), [codex](https://learn.chatgpt.com/docs/non-interactive-mode), [gemini](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/tutorials/automation.md), [ollama](https://docs.ollama.com/cli) and [opencode](https://opencode.ai/docs/cli/commands). They are command templates. Verify local CLI flags, input handling, permissions and model availability before using them. A raw local model needs a harness for tool use. The runtime does not install tools, change safety settings or provide a sandbox.

For other tools or CLI versions use `{"adapter":"command","argv":["my-agent","--model","{model}"],"model":"local","cwd":"/work/agent"}`. Whole arguments {model} and {effort} are substituted from the trusted profile. Commands receive the brief on stdin without a shell. PATH, LANG, SYSTEMROOT and TMPDIR are inherited where present. Add any other required variable names to env. Avoid sharing credentials and writable directories across trust boundaries. The runtime serializes command workers using the same resolved working directory in one profile.

The launch command waits for completion. The default timeout is 900 seconds. Set timeout in seconds to fit the work. A zero exit reports completed, a nonzero exit reports failed. Check the actual output. The one-shot adapter cannot reattach or stop a remote session. A timeout or lost reply leaves a pending claim. Inspect the provider and any child processes before recording a terminal observation.

**Session driver.** Use `{"adapter":"driver","argv":["my-session-bridge"],"cwd":"/work/bridge"}` for any provider with session management. The bridge receives one JSON request on stdin per invocation. Fields include action, worker, stage, item, token and any specified model, provider and effort. Launch includes brief. Subsequent requests include session, which may be null during recovery. Resolve unknown sessions by token. Use the token as the provider idempotency key and isolate workers at the driver.

Return a single JSON object with state and optionally session and output, both strings. States are unknown, live, paused, stopped, failed and completed. Live and paused require an ID. Nonzero driver exits indicate uncertain delivery. Status must be read-only. Resume requires a paused session. Stop requires confirmed live or paused status. Collect must preserve the actual state.

```sh
python3 runtime.py --profile ../host.json status TOKEN
python3 runtime.py --profile ../host.json resume TOKEN
python3 runtime.py --profile ../host.json stop TOKEN
python3 runtime.py --profile ../host.json collect TOKEN
```

Choose the applicable action. A driver's resume continues a provider session. The controller's resume retries a fenced, failed workflow stage with a new assignment.

## Evidence and recovery

An agent exit never awards credit. The coordinator checks the actual work and records evidence separately. For a completed stage use

```sh
python3 campaign.py pass ITEM TOKEN https://example.org/verified-result
python3 runtime.py --profile ../host.json publish
```

For a confirmed failed or stopped worker use campaign.py fail and the [recovery procedure](CONTROLLER.md). Keep acceptance checks, review, integration and independent audit separate. Avoid launching any agent from a snapshot alone.

## Moving to another host

The local board is the default. To share a checkpoint, add **one** store object to the private profile. Examples

| Backend | Profile field |
| --- | --- |
| Private shared directory with atomic rename and exclusive creation | `"store":{"kind":"folder","directory":"/private/run-42"}` |
| Private Git repository with a dedicated branch | `"store":{"kind":"git","remote":"ssh://git@example.org/team/private.git","branch":"campaign/run-42"}` |
| Private HTTPS object with conditional writes | `"store":{"kind":"https","url":"https://example.org/private/run-42","token_env":"CAMPAIGN_STORE_TOKEN"}` |

Use one location per campaign. Git uses the host's configured access, commits only checkpoint.json and never force pushes. Use an empty dedicated branch name and protect against branch deletion. HTTPS requires a strong ETag, GET, conditional PUT with If-Match or If-None-Match, and no redirects. Ensure the service enforces these preconditions before using it. Never embed credentials in URLs. Use a trusted private store. A checkpoint can contain sensitive notes and evidence.

1. On the original host run `python3 runtime.py --profile ../host.json publish`. Runtime operations save changes automatically. Publish again after direct board.py or campaign.py changes. Preserve the local .checkpoint revision marker.
2. Fence the previous coordinator. On the new host create an empty private directory. From the dashboard source run `python3 runtime.py --root /private/new --profile /private/new-host.json restore` with a profile pointing to the same store. The board contains the task definitions and receipts. Reinstall the same trusted skills. Restore working trees, evidence and provider access separately.
3. Run recover and compare its last observations with live sessions, jobs, Git and CI using [reconcile](CONTROLLER.md). A claim with no response is ambiguous. Check the token before taking action. A different host may record verified observations. An unlaunched reservation belongs to the original host. Confirm it never launched and fail it before assigning a replacement. Future stages may use different workers and providers.
4. A stale writer stops on conflict. Preserve any unsaved results, restore the winning revision in a fresh directory and reconcile. Never delete a receipt to force a retry. These checks prevent repeated launch attempts from a shared checkpoint. They cannot guarantee exactly-once effects in a remote service.

## Hosted assistants and scheduled jobs

Where a host provides only a repository connector, use native handoffs and a private branch. Fetch data.json at a known head into a fresh private directory. Run board.py validate, campaign.py snapshot and runtime.py recover. For each new native handoff persist the resulting data.json with a conditional branch update against that head **before** delegating. On conflict discard the unissued request and reload. Save each observation and evidence update the same way. Without conditional writes use one fenced coordinator and keep unattended dispatch disabled. Do not combine connector commits with a separate store for the same campaign.

Use an available authorized scheduler or event hook to start a fresh pass. Restore, inspect outstanding claims, update evidence, plan and dispatch only new assignments, then checkpoint. Stop at the agreed finish line. If the host lacks a scheduler, report that recovery requires another invocation. A plugin installation does not arrange recurring runs, reserve compute or keep a session alive.
