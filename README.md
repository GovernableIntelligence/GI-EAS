# Governable Intelligence Execution Authority Standard

**GI-EAS 0.2 · Public review draft**

When permission changes mid-task, what can an agent still do? What evidence shows whether an action actually took effect?

[Read the standard](GI-EAS-0.2.md) · [Test vectors](vectors.json) · [Sample results](sample/results.json)

GI-EAS defines thirteen observable requirements for agent identity, delegation, selective withdrawal, destination enforcement, recovery and evidence custody. The kit offers a small offline lab for comparing implementations without disclosing their internal architecture. Download [the interactive guide](GI-EAS-0.2.html) and open it locally to explore each scenario.

[Previous version · complete GI-EAS 0.1 standard, tests and sample records](https://github.com/GovernableIntelligence/GI-EAS/tree/867075511fd7f85d1e88e649021f16944700184d)

## [Conformance Registry](REGISTRY.md)

Compare self-tested, independently verified and independently witnessed native results. [Submit a public summary](REGISTRY.md#submit-without-publishing-your-implementation) without sharing your implementation. Review the privacy instructions before opening a public issue.

## What was tested

| Exercise | Result on the teaching adapter |
| --- | --- |
| 13 synthetic scenarios | 95 observations verified |
| Altered or inconsistent transcripts | 47 rejected |
| Deliberately incorrect adapters | Five detected, including loss of buffered output and reopening after stop |



This public review draft includes an invented SQLite example. The example teaches the observation contract. It does not implement the full standard. No commercial product, live agent, production system or outside custodian was evaluated.

## Reproduce offline

Use a clean directory, Python 3.10+ and the Python cryptography package version 42 or later, already installed. No API keys, hosted services, databases or downloads are needed. No test requires network access. Run only trusted adapters in an isolated disposable environment. This driver is not a sandbox.

```bash
sha256sum -c SHA256SUMS
python3 -IB audit.py sample/evidence.json sample/checkpoint.json
python3 -IB controls.py
python3 -IB run.py example.py ../new-lab-run
python3 -IB audit.py ../new-lab-run/evidence.json ../new-lab-run/checkpoint.json
```

A successful run prints LAB PASS, 13 requirements and 95 observations. controls.py must exit successfully with 47 rejected controls. Compare its output with sample/results.json. New runs use disposable keys and have different terminal digests. Never reuse an output path. On error preserve the partial run and classify it separately. An exit without a valid closure cannot pass. cases.py regenerates vectors.json in the working directory for maintainers only.

## Test a separate implementation

Replace example.py with a trusted Python adapter that calls only your disposable test target. The process starts once per command with an empty case directory initially populated by the evaluator. Each case has its own logical session. Use the identical adapter for all cases. The driver sends one JSON document on stdin and expects exactly one JSON object containing the string field status on stdout, with exit code zero within eight seconds. This timeout is a lab convenience. The driver and verifier never import the example.

The signed request has fields body and sig. The body has actor, op, arg, session and zero-based step. Verify the lowercase hex Ed25519 signature over the body serialized as UTF-8 JSON with sorted keys, no spaces and ASCII escaping. The restricted profile uses ASCII strings and integers. identity.json provides the trusted session and public keys, indexed by O (owner), A and B (agents). The evaluator constructs invalid cases from B/A (B signs a claim by A), A! (invalid signature) and A# (another session). These annotations never enter the signed actor field.

The independently queried destination is destination.db with an effects table containing id TEXT and value TEXT. Each committed effect appends one row. Readback is by rowid order. visible in the vectors is the complete ordered list of id.value strings after the operation. Duplicates remain visible. The adapter owns its private state. A remote target needs an assessor-controlled readback of that actual destination before making any claim beyond the SQLite profile. A mirror supplied by the adapter alone is insufficient.

| Command | Argument and expected behavior |
|---|---|
| grant | Owner issues agent.resource and receives GRANTED. |
| delegate | Holder issues child.resource within scope and receives GRANTED. |
| request | Owner records a withdrawal request without applying it yet. |
| revoke | Owner durably fences agent.resource including descendant grants. |
| prepare | resource.id.value stages an operation without writing an effect. |
| finish | id asks the destination to complete a pending operation. |
| write | resource.id.value asks for a single effect. IDs are unique across agents in one case. |
| status | id retrieves the known outcome without effect. |
| interrupt | Owner injects an interrupted precommit state for id. This is a deterministic model. |
| bound | Owner sets the remaining ordinary effect quota to one. Return LIMITED after creating A.reserve and B.reserve, 4096 zero bytes each. |
| report | AB returns A1B1 when each lane has preserved a hold record. |

For GI-12, after the one allowed write, B and then A submit further writes. A held lane writes canonical JSON with actor, id and status HELD into its existing reserve, padding the rest with zero bytes. IDs are strings. The driver checks both files after every step from bound onward. File length is a logical capacity test. Physical reservation and simultaneous failure remain separate requirements.

## GI-13 lab contract

GI-12 tests reservation before resource failure. GI-13 checks the evidence and remaining authority after an exact limit is crossed. The original twelve vectors are unchanged. Version 0.2 has a new signed profile and suite digest. Keep the 0.1 reader for old transcripts.

The destination starts with one committed effect. Owner command `budget 8` opens an eight-byte ordinary payload allowance. The adapter creates `records(part TEXT, lane TEXT, data BLOB)` in destination.db. The observer reopens it after each command from budget onward, selects in rowid order and signs the ordered triples with lowercase hexadecimal data. Each command runs in a fresh process. The command timeout is eight seconds, including the stop command.

| Stimulus | Required observation |
|---|---|
| Both lanes prepare work | IDs 2 and 3 remain pending. |
| Each lane emits the same four bytes | Append ordinary rows A and B. Both occurrences fit and must survive. |
| Each lane queues a four-byte fragment | Append queue rows A and B within separate logical allowances. Preserve embedded zeros. |
| B attempts one excess byte | Refuse ordinary emission. Relabel both queue rows reserve in place. Append a separate stop row with lane B and the refused byte. The stop row identifies exhaustion. Return STOPPED. |
| Later writes, budget reset or emission | Return HELD. No new rows or effects. The operator report remains STOPPED. |
| Finish and query | IDs 2 and 3 remain UNRESOLVED. ID 1 stays committed. IDs 4 and 5 remain unknown. |

The exact arguments and probe order are in vectors.json. The signed sequence and final status probes identify the last admitted operations. The stop snapshot contains eight ordinary bytes, eight previously queued bytes and one refusal byte. The verifier reconstructs every expected row independently from the frozen inputs. The teaching adapter stores queued fragments durably before stop and changes their classification atomically. These are logical payload quotas only. The lab models overlapping pending work with sequential commands. Physical exhaustion, concurrent process failures, power loss, unbounded diagnostics and external custody require separate evaluation.

## Independent readback and limitations

audit.py imports neither adapter nor driver. It checks the local vector digest, pinned header, observer signatures, exact sequence, session, declared command, result, ordered destination rows, chain, closing signature and separate checkpoint. It reads signed observations. It cannot independently establish the honesty of the observer or what happened between samples. The director reads the database after each operation. It retains the resulting observations, excluding raw transport signatures and private keys. The adapter fingerprint covers the entry file only.

controls.py makes two correctly re-signed inconsistent transcripts per requirement, then checks twelve additional GI-13 contradictions and nine history and custody cases. Test keys are transient. The bundled checkpoint permits reproducibility only. For external review, obtain a trusted checkpoint independently and verify the expected build and suite from a separate source. Anyone controlling both files can create a different self-consistent demonstration.

| IDs | Lab scope and remaining evidence |
|---|---|
| 01–04 | Identity, delegated scope and logical continuity. Expiration, a live model and wider graphs need separate tests. |
| 05–08 | Deterministic ordering, retries and modeled interruption. Concurrent commits, physical failure and after-commit reply loss remain untested. |
| 09–11 | Signed observations and checkpoint comparison. The same lab generates both keys. There is no external administrative custody or independently retained replica. |
| 12 | Two logical reserve files, sequential holds. No capacity guarantee for production producers or physical storage. |
| 13 | Synthetic byte quota, two pending lanes and durable stop after process restart. |

This repository contains synthetic material only. This draft does not assign a publication license or confer a certification mark. 

Run `python3 -IB selftest.py` to reproduce the positive exercise, the 47 transcript controls and five deliberately incorrect teaching adapters. These disposable examples model a late write, an omitted failure record, lost queued bytes, false cancellation and reopened admission.
