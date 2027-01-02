# Specification assurance

Use one item per independently revisable specification. Register every top-level claim before proof work. Keep the inventory and evidence private. The gate applies to enrolled items only. The coordinator must reconcile enrollment against the original request. Existing boards remain readable.

## Freeze and check

A human reviews the intended domain, the meaning of the result and all assumptions. Review the actual definitions. Include transitive semantic dependencies, extraction settings and toolchain pins in the source inventory. Keep proof bodies separate. The checker hashes listed files only. Review imports for omissions and protect the approved digest outside the worker branch.

For a Lean project, adapt this trusted manifest in the project root. The declarations live in a prebuilt module. Use fully qualified names and explicit types including all parameters. A joint witness must satisfy all premises at once. Define Intended independently. Prove a counterexample for each deliberately wrong implementation using the same result predicate.

```json
{
  "sources": ["Contract.lean", "lean-toolchain", "lake-manifest.json"],
  "imports": ["Certificates"],
  "proof": ["Claims.correct", "∀ x : Nat, P x → Good x (runImpl x)"],
  "witness": ["Claims.live", "∃ x : Nat, Intended x ∧ P x"],
  "coverage": ["Claims.covers", "∀ x : Nat, Intended x → P x"],
  "mutants": {
    "constant": ["Claims.rejectZero", "∃ x : Nat, Intended x ∧ P x ∧ ¬ Good x 0"]
  }
}
```

Run `python3 dashboard/assurance.py contract.json` to compute the digest. In a clean trusted checkout, rebuild the certificates, then run the same command with `--expected APPROVED_DIGEST`. This invokes Lake and Lean, checks declaration types and inspects printed axiom dependencies against the standard three. Missing tools, timeouts, type errors and unrecognized reports fail the run. Execute only trusted manifests and imports in an isolated build. A printed axiom report is a diagnostic. Independently replay release proofs. This helper cannot establish that the chosen predicates capture intent.

## Record results

Use `python3 dashboard/board.py --data PRIVATE/data.json assure ITEM CLAIM record.json`. Start with domain, spec_sha256, full commit and named mutants with null values. Replace the complete record as evidence arrives. For example, a partially checked claim could look like this.

```json
{
  "domain": "All natural numbers",
  "spec_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "commit": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "proof": "https://example.org/build/proof",
  "witness": "https://example.org/build/live",
  "samples": "https://example.org/tests/cases",
  "mutants": {"constant": null}
}
```

For verification supply HTTPS evidence for proof, witness, coverage, semantics (independent comparison) and human_review (named human signoff). Replace each null with an object such as `{"outcome":"killed","evidence":"https://example.org/build/rejectZero"}`. Use survived or inconclusive for other outcomes. A timeout, compile failure or missing baseline is inconclusive. Only killed counts as detected. Include all registered mutants in the denominator. A sample link never substitutes for a coverage theorem. For other languages provide equivalent independently reviewed artifacts.

The board checks record structure, commit equality and completeness. It cannot authenticate links, identify a human, verify the inventory or rerun external evidence. Reviewers must inspect artifacts and check the exact revision. Use reopen to invalidate results and dependent items. For an approved change of scope retain the prior item as superseded and explicitly reconcile it in the audit. Never silently narrow a domain. Keep partial claims open.
