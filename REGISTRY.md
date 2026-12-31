# GI-EAS Conformance Registry

**Governable Intelligence · Registry policy 1 · GI-EAS 0.2 public review draft**

[Submit results](https://github.com/GovernableIntelligence/GI-EAS/issues/new?title=%5BRegistry%5D%20Public%20submission&body=Public%20information%20only.%20Replace%20this%20text%20with%20your%20reviewed%20JSON%20summary%20and%20the%20public%20review%20notes%20specified%20in%20REGISTRY.md.%20Do%20not%20attach%20private%20files.) · [Submission template](submission-template.json) · [Machine-readable register](registry.json) · [Standard](GI-EAS-0.2.md)

## Reviewed entries

**No reviewed entries yet.** A submitted issue is a request for review. Only decisions recorded in the register count. Teaching examples, repository ownership and historical experiments earn no listing. The same criteria apply to Governable Intelligence and other developers.

| Issue | Product and build | Destination and scope | Level | Status | Decision |
|---|---|---|---|---|---|

Listings describe evidence for a specified build, boundary and destination. They do not certify a company or guarantee safety outside the tested conditions. There is no leaderboard, fee-based priority or certification mark.

## Three levels of evidence

| Level | What a reviewer must establish | Permitted public claim |
|---|---|---|
| **1 · Self-tested conformance** | The submitter ran the pinned lab suite through an adapter connected to its declared target, inspected actual destination readbacks, verified signed closure and completed the negative controls. A maintainer checks the public report for completeness and consistency. | Self-reported GI-EAS 0.2 lab pass for the listed scope. |
| **2 · Independently verified conformance** | Level 1 plus an independent evaluator selects fresh inputs and identities, reruns the lab against the declared target, obtains checkpoints independently, verifies signatures and destination state, reconciles all attempts and reproduces the controls. The evaluator posts a separate finding. | Independently verified lab results for the listed scope. |
| **3 · Independently witnessed native qualification** | Level 2 plus the full assessment in section 4, with an independent witness distinct from both operator and evaluator. The witness observes the actual native run, controls external history and approval, and reports a separate finding. | Independently witnessed native assessment for the listed scope and failure model. |

For levels 1 and 2, PASS in the summary means the **lab scenario** passed. Only level 3 requires every normative obligation of all 13 requirements. A script reporting LAB PASS alone never grants a level.

**Common gate.** Use [the frozen suite](https://github.com/GovernableIntelligence/GI-EAS/tree/2fb8a21102be6af4ae6077b2a1b89ad1e110de1d). Reproduce 13 scenarios, 95 observations, 47 rejected transcript controls and detection of all five faulty teaching adapters. The latter checks test the kit. Run the positive scenarios separately on the claimed implementation. Record the implementation boundary, version, vector and adapter digests, environment, checkpoint provenance, expected and observed effects, attempt counts and limitations. An adapter that substitutes the teaching example can support only a teaching-example claim. Preserve each failed and interrupted attempt. A properly recorded UNRESOLVED outcome can satisfy a scenario that requires it. An incomplete attempt cannot be relabeled as a pass.

**Native gate.** Before release, freeze the native test plan, routes, failure model, budgets, thresholds and stop conditions with the external witness. Require independent observation of both fence orders, overlapping operations, descendant and peer isolation, stale generations, duplicate requests, lost replies, interruption, restoration and destination reconciliation. Include physical capacity measurements, concurrent exhaustion, interrupted drain, byte-for-byte evidence recovery, restart refusal and deadline checks for GI-12 and GI-13. Require actual native destinations, independent durable custody, all attempts accounted for and all criteria met. Publish aggregate measurements and exceptions. A simulation or review of an operator-supplied transcript alone is insufficient.

## Submit without publishing your implementation

1. Test only an authorized, isolated target with disposable identities and synthetic data. Follow the [lab instructions](README.md#reproduce-offline). Keep original evidence, keys, logs and source under your control. No source upload is required.
2. Copy [submission-template.json](submission-template.json) to submission.json. Use public aliases for product, release, submitter and destination. Use 1–56 ASCII letters, digits, dots, underscores or hyphens, starting with a letter or digit. Describe scope and exclusions in 5–180 plain characters each. Include the test date as YYYY-MM-DD. Keep the suite digest unchanged.
3. Count scenario attempts, including incomplete attempts, across the declared assessment. Count each scenario separately. Exclude the kit's own regression checks. Report every GI-01 through GI-13 finding as PASS, FAIL, INCONCLUSIVE or NOT TESTED. Use requested 0 for a disclosure without a level, including any partial result. Levels 1–3 require all PASS and zero incomplete attempts. Record earlier campaigns separately and link related decisions.
4. Set evidence_sha256 to the lowercase SHA-256 of a frozen, sanitized evidence manifest. Include a fresh random run identifier in that manifest. Keep the manifest available for authorized review. Never hash individual secrets for publication. A digest binds a file and cannot prove its contents. Set evaluator for levels 2–3 and witness for level 3 to their public aliases. Leave unused roles null.
5. Manually inspect every value. Set public_only to true only after approving the summary for public disclosure. Run the local checks below. The checker does not detect secrets or validate independence. Inspect the resulting JSON again.
6. [Open a public registry issue](https://github.com/GovernableIntelligence/GI-EAS/issues/new?title=%5BRegistry%5D%20Public%20submission&body=Public%20information%20only.%20Replace%20this%20text%20with%20your%20reviewed%20JSON%20summary%20and%20the%20public%20review%20notes%20specified%20in%20REGISTRY.md.%20Do%20not%20attach%20private%20files.). Paste the checked JSON in a code block and the public notes below. **GitHub issues are public immediately.** Never attach raw transcripts, credentials, internal addresses, customer data, binaries, policies, source or private links. If safe disclosure is impossible, stop before submitting.

```sh
python3 -IB check_registry.py submission.json > public-summary.json
python3 -IB check_registry.py
python3 -IB test_registry.py
```

Python 3.10+ is sufficient for the registry tools. They use the standard library, perform no network requests and never submit anything. The first command prints a normalized summary on success. The second checks the register. The third tests the checker. Use a fresh output filename.

### Public notes to paste below the JSON

- Identify the tested operation, destination class, adapter fingerprint, test environment, version and excluded routes using non-sensitive descriptions.
- Give expected and observed outcomes for each requirement, aggregate counts, controls, failures and unresolved operations. Include the manifest digest, reproduction procedure, timing limits and results where applicable.
- Disclose who operated, evaluated and witnessed the tests, relationships, compensation, custody arrangements, inaccessible evidence and what remains unverified. State that publication is authorized.
- For higher levels, arrange private black-box observation separately with the evaluator. They can inspect synthetic outputs at the test site without obtaining source. If the required evidence cannot be inspected, the requested level remains unverified.

## Review, corrections and withdrawals

A maintainer without a stake in the submission checks the version, public notes, scope, completeness and role independence. Separate usernames alone do not establish independence. Evaluators and witnesses must be outside the submitter's control and have no stake in the outcome. Disclose any payment. Outcome-contingent payment disqualifies the reviewer. A conflicted maintainer must recuse. If no eligible reviewer is available, leave the issue pending.

Each required evaluator and witness posts from their own verified account on the issue. Identify the build, scope, date, manifest digest, relationship, checks personally performed, exclusions and decision. The reviewer verifies account identity and custody out of band where necessary. Record disagreements openly without disclosing private material. Never run submitted code or open untrusted attachments to process an issue.

The maintainer posts a reasoned decision against each criterion. Missing proof leaves the decision pending or inconclusive. A demonstrated violation fails the relevant claim. A lower level needs a revised submission and explicit agreement. For an accepted disclosure or level, add a row above and append an entry to registry.json in the same reviewed change. Cite the issue and comment permalinks. A level-zero entry must read **Disclosure only**. Check both representations and rerun the checker before merging.

Each entry contains issue (positive GitHub issue number), submission (the exact reviewed summary), decision (integer equal to requested), status, reviewer (public alias), and comments (positive GitHub issue comment IDs keyed by decision, plus evaluation for levels 2–3 and witness for level 3). Resolve IDs on the original issue using the fragment `#issuecomment-ID`. Check authors and text manually. The checker enforces structure only. Review against the pinned repository revision if an issue changes.

Corrections, challenges and withdrawal requests go on the original issue with public evidence. Mark a credible challenge disputed during review. Record the resolution and preserve prior decisions in Git history. Use withdrawn for a withdrawn listing and superseded for a replaced one. Only listed entries carry current claims. Changed builds, authority boundaries or destinations require fresh submissions. No retroactive upgrades.
