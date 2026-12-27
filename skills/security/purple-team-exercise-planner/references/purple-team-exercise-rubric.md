# Purple Team Exercise Rubric

## Table of Contents

- [1. Authorization and Safety Gates](#1-authorization-and-safety-gates)
- [2. Hypothesis-to-Telemetry Mapping](#2-hypothesis-to-telemetry-mapping)
- [3. Detection Checkpoints and Timing](#3-detection-checkpoints-and-timing)
- [4. Rollback, Cleanup, and Scope](#4-rollback-cleanup-and-scope)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Authorization and Safety Gates

- Every exercise requires written authorization, a bounded scope, named red and blue roles, and a single person empowered to call a halt.
- No written authorization or unnamed halt authority: scenario design must not proceed.
- Stop conditions must name triggers and an abort owner: unauthorized asset contact, production data exposure, unintended persistence, telemetry loss, containment failure, participant safety concern.

## 2. Hypothesis-to-Telemetry Mapping

- Each threat hypothesis states an assumed precondition, an approved benign emulation action at an abstract level, and a MITRE ATT&CK reference used for defensive coverage mapping only.
- For every hypothesis: expected log telemetry by source, event type, key fields, collection latency, and retention requirements.
- ATT&CK references are coverage labels only; never include commands, payloads, or exploitation steps.

## 3. Detection Checkpoints and Timing

- Each checkpoint names the observable signal, alert logic description without query code, expected alert latency, and evidence artifact.
- Containment timing targets are proposed until calibrated; separate target values from measured values.
- Never present proposed timing targets as observed detection results.

## 4. Rollback, Cleanup, and Scope

- Every plan needs rollback and cleanup steps restoring the environment to its pre-exercise state.
- Production-window exercises require explicit isolation guardrails; out-of-scope assets must never be contacted.
- No credential harvesting, live exploit payloads, or unauthorized targeting under any circumstances.

## 5. Severity Classes

| Class | Meaning |
| :--- | :--- |
| Blocker | Missing authorization, missing halt authority, production scope without guardrails, or live payloads |
| High | Missing red-action to blue-telemetry to expected-alert mapping, or missing rollback/cleanup |
| Medium | Untuned telemetry, missing retention requirements, unowned gap backlog items |
| Low | Documentation or scheduling gaps |

## 6. Edge Cases

- Telemetry inventory incomplete → mark affected checkpoints provisional; list exact log sources and fields to confirm before execution.
- Timing targets lack a baseline → label them proposed; record as calibration questions for the debrief.
- Artifact or measurement unavailable → state evidence is pending; never claim an observed detection result.
- Scope expansion requested mid-exercise → treat as a new change request requiring fresh authorization and review.
