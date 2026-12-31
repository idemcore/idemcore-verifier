# Cross-Silicon Handoff Verifier (v1.2.0)

Offline verifier and public bundle for [draft-wick-ai-cross-silicon-handoff-00](https://datatracker.ietf.org/doc/draft-wick-ai-cross-silicon-handoff/00/) (`idemcore-cross-silicon-handoff/v1`).

From the repository root:

```sh
python3 evidence/cross-silicon-handoff-v1/verify_bundle.py
```

The command makes no network requests. Unsigned checks require only Python 3.9 or later. Install `cryptography>=41` (or PyNaCl) to also check the Ed25519 vectors; without either library the bundle reports those two vectors as skipped and checks the unsigned NV-5 vector.

## Two distinct kinds of content

### 1. Live training job (31 December 2026)

The live Qwen3-30B-A3B mixture-of-experts job `trjob_224ef1b8dee02d91e2b13f2f` performed 60 steps of LoRA fine-tuning. The model has 30.5B total parameters and 3.3B active parameters.

Recorded hardware sequence: **NVIDIA L40S (steps 0–32) → AMD MI300X (steps 32–50) → NVIDIA L40S (steps 50–60)**.

- [`live/trjob_224ef1b8dee02d91e2b13f2f.receipt.json`](live/trjob_224ef1b8dee02d91e2b13f2f.receipt.json) is the unchanged public training receipt, format `idemcore-pot-public-receipt/v1`. Its `receipt_sha256` is `1355611ccbae0824d72b485be8cbb70d9f2f27964b61bd63ed927e7a0c1c9fcd`.
- The final adapter SHA-256 is `6ecf6cf3b663ed6fad8b7bf5f1e931f46052094b1b6782044208f2705748940c`. The author reported that a continuous 60-step run on NVIDIA L40S with the same dataset produced the same adapter.
- [`live/trjob_224ef1b8dee02d91e2b13f2f.handoff-summary.json`](live/trjob_224ef1b8dee02d91e2b13f2f.handoff-summary.json) separately records the hardware handoffs and that reported comparison.

The original public training receipt describes its own contents as a single training record (`comparison: single-device`) and lists only NVIDIA L40S. It does not encode the handoff history. We have preserved it byte for byte rather than changing its contents. The accompanying summary is not covered by the training receipt digest, and neither file converts this live run into an `idemcore-cross-silicon-handoff/v1` receipt.

The bundle recomputes the public training receipt digest and its 60-step Merkle root, and checks consistency with the accompanying summary. It does not re-execute training. The separate continuous-run artifacts are not included, so a third party cannot independently establish the reported adapter equality from this bundle alone; doing so requires obtaining or regenerating the outputs.

### 2. Canonical specification test vectors

**All files in `vectors/` are synthetic conformance tests.** Their digests are computed from public test strings. They are not records of hardware execution and do not constitute evidence for the four-vendor experiments described in Appendix A of the Internet-Draft.

- `vectors/positive-four-vendor.json`: an illustrative interoperability vector using the coarse wire labels for NVIDIA GPU and AMD GPU (`commercial-gpu`), Google Cloud TPU (`cloud-tpu`), and Intel Server CPU (`server-cpu`), followed by a return to `commercial-gpu`.
- `vectors/positive-continuous-reference.json`: a synthetic continuous trajectory with the same terminal commitments.
- `vectors/synthetic-steps.json`: the synthetic per-step state commitments used to recompute the entire chain.
- `vectors/positive-signed.json`: a signed envelope using the publicly known RFC 8032 test key. **Never trust this test key for production.**
- Six negative cases from Section 7 of the draft:

| Code | Rejection condition | Files |
|---|---|---|
| NV-1 | Step Gap | `vectors/NV-1.json` |
| NV-2 | State Discontinuity | `vectors/NV-2.json` |
| NV-3 | Chain Break | `vectors/NV-3.json` |
| NV-4 | Terminal Mismatch | `vectors/NV-4.json`, `vectors/NV-4-chain.json` |
| NV-5 | Tampered Digest / Bad Signature | `vectors/NV-5.json`, `vectors/NV-5-signature.json` |
| NV-6 | Non-Canonical JSON | `vectors/NV-6.json`, `vectors/NV-6-duplicate-key.json`, `vectors/NV-6-uppercase.json` |

The NV-1 through NV-4 vectors have recomputed receipt identifiers, so they isolate the continuity or terminal error. The synthetic vectors set all `reference_equivalence` fields to `false` because they do not represent hardware experiments.

## Verify an individual receipt

```sh
python3 -m idemcore_verify cross-silicon evidence/cross-silicon-handoff-v1/vectors/positive-four-vendor.json \
  --reference evidence/cross-silicon-handoff-v1/vectors/positive-continuous-reference.json \
  --steps evidence/cross-silicon-handoff-v1/vectors/synthetic-steps.json

# After installing the package:
idemcore-verify cross-silicon receipt.json --json
```

Exit status is 0 on success and nonzero on failure.

The verifier checks RFC 8785 canonical JSON, the receipt schema, the initial chain, all five continuity invariants, both terminal digests, and `receipt_id`:

1. Step Contiguity.
2. State Commitment Match.
3. Chain Continuity.
4. Workload Identity Match across reference trajectories and separately emitted receipts (`--join`).
5. Terminal Equivalence when a reference trajectory is supplied (`--reference`).

Supported chain profile: `sha256-step-chain/v1`. Other profiles fail closed because this verifier does not implement their rules. A receipt contains boundary commitments, not every intermediate step. Use `--steps` to recompute all intermediate chain values. The steps file is canonical JSON with `start_step` and `state_digests`, an array containing the state at the start step and at every subsequent step through the final step. If a receipt begins after step 0, the verifier reports that its initial chain was not present.

The verifier accepts the closed set of fields illustrated in Section 5.1 and rejects unknown fields. `reference_equivalence` values are issuer statements; only a supplied reference trajectory provides a comparison.

## Ed25519 signatures

The Internet-Draft permits detached and enveloped Ed25519 signatures but does not define an envelope layout. This implementation defines both forms as signatures over the exact RFC 8785 bytes of the complete receipt, including `receipt_id`.

An envelope is a canonical JSON object with exactly these fields:

```json
{"alg": "Ed25519", "receipt": {}, "signature": "<128 lowercase hexadecimal characters>"}
```

Replace the empty object with the complete receipt. Always obtain the public key through a separately trusted channel:

```sh
python3 -m idemcore_verify cross-silicon signed.json --key PINNED_PUBLIC_KEY_HEX --require-signature
python3 -m idemcore_verify cross-silicon receipt.json --signature receipt.sig --key pinned-public-key.txt
```

A detached signature file contains either 64 raw bytes or 128 lowercase hexadecimal characters with no trailing newline. Signed receipts without a pinned key fail. Signature verification uses the repository's strict Ed25519 checks.

```SHA256SUMS.txt~~~ lists the checksums of the files in this bundle. It detects accidental changes; authenticity depends on obtaining the bundle from a trusted source.

Naming hardware products does not imply endorsement by, or a partnership with, any hardware vendor.
