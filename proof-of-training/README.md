# Idemcore Proof-of-Training: public evidence

Public receipts and an offline checker for the report *Idemcore Proof-of-Training: Bit-Identical LLM Training across GPU Vendors, with Live Cross-Vendor Mid-Training Checkpoint Handoff* (version 1.0, 30 December 2026).

## Check the bundle

Python 3.9 or newer, standard library only:

```
python3 proof-of-training/verify_pot_receipts.py
```

Exit status 0 and `RESULT: PASS` mean that every check passed.

## What is here

| Files | Tier | Workload |
|---|---|---|
| 01-02 | M1 | Deterministic LoRA, dense models (Qwen3-0.6B, Mistral-7B-v0.3) |
| 03-06 | M2 | Deterministic LoRA, MoE models |
| 07 | M3 | Full-parameter training of Qwen3-0.6B |
| 08 | M3 | Live cross-vendor mid-training checkpoint handoff |
| 09-10 | M3 | Compressed MoE QAT recovery |
| 11-12 | - | Deterministic serving |

MoE models: Qwen3-30B-A3B (30.5B total / 3.3B active) and Mistral 5 Nano (95.2B total / 6.7B active).

In receipt 08, training ran for 500 steps on an AMD Instinct MI300X, the checkpoint was transferred over the network, and an NVIDIA L40S ran steps 501-1000. The model, optimizer-state and full resume-state digests at steps 500 and 1000 equal those of uninterrupted 1000-step runs on either GPU. The run was first made on 29 December 2026 and repeated on 30 December 2026 to record the state digests. The reference comparison, the ratios and the same-device resume check in receipt 07 come from the 29 December runs.

## What the checker does

- Recomputes the SHA-256 of every receipt file and the `receipt_sha256` of every receipt.
- Recomputes `bundle_merkle_root` over all receipts.
- Recomputes every Merkle root for which leaves are published.
- Checks that runs marked `identical` carry the same digests on different chips, and that the handoff state before transfer equals the state after loading.
- Changes one byte of each receipt and confirms that the change is rejected.

## Format

- Canonical form: JSON with sorted keys, no whitespace and ASCII only. Decimal figures are strings.
- `receipt_sha256` = SHA-256 of the line `idemcore-pot-public-receipt/v1`, a newline, and the canonical receipt without that field.
- Merkle root: leaves are the raw 32-byte digests; a parent is SHA-256 of its left and right children; an odd node at the end of a level is paired with itself.
- `joined`: SHA-256 of the concatenated hexadecimal strings.
- `sequences`: one digest per training step; the last equals the named digest.
- `optimizer_state_sha256` and `resume_state_sha256` are one-way SHA-256 digests over a fixed, canonical encoding of the optimizer state and of the full state needed to resume.
- Dates are in UTC+7. Weight sizes use 1 GB = 1,000,000,000 bytes.

## Limits

- These are public summaries of measurements made by Idemcore. The checker confirms that the published records are intact and consistent with each other. It does not re-run training or inference.
- Receipts are not signed. Compare `bundle_merkle_root` with the value printed in the report.
- Trained weights, checkpoints and the runtime are not included. Digests without published leaves cannot be recomputed from this bundle.
- `comparison: single-device` means no cross-vendor comparison was made.
- For the compressed models, bit identity covers inference only.
- Speed and memory figures are relative to Idemcore's own reference implementations.
- This format is separate from the log format checked by `idemcore-verify`.

## License

Apache-2.0 (see `../LICENSE`). The license covers these files only. Model names belong to their owners.
