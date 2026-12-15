# N1 bit-match: Google Cloud TPU v6e

Result: **PASS** (bit-identical to the pinned reference digests below).

| Field | Value |
|---|---|
| Chip | Google Cloud TPU v6e |
| Result | PASS |
| Date | 2026-12-15 |

## Digests (SHA-256)

| What | SHA-256 |
|---|---|
| Qwen2.5-1.5B-Instruct N1 container (file) | `9d0eb0fa60d7f982b3b6607188456591c72f673f12f0c389643df6f817e19a40` |
| Reference digest, Qwen2.5-1.5B all-prompts chain (pinned; the chip result equals it) | `98b081eb4beea0fb1ee95ed02b97b27b35cfc5755080cdb076bf580969c8fe9d` |
| Qwen2.5-7B-Instruct N1 container (file) | `0a875a32e4d33d46d10a61ff62bdb2d225f8feed26cfe470a3094b1b6a6ec3ae` |
| Reference digest, Qwen2.5-7B workload G16 (pinned; the chip result equals it) | `9a27c60a1a64c101f5ac4f76e8393fc36f3a9ad995edcb3be92af7c48a232adf` |
| Reference digest, Qwen2.5-7B workload T (pinned; the chip result equals it) | `d39cc208a23f86a03bb8516b6a0cc3ad17fa479e4c770d01e535459bf337b2b3` |

## How to self-verify

1. A run of the same container on your own device must give a chain digest equal to the reference digest above. Equal means bit-identical; any difference is a FAIL.
2. The per-position digest logs of this result are in `samples/`: [`samples/n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/), [`samples/n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/`](../../samples/n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/). `make verify` (or `python3 -m idemcore_verify samples`) recomputes every published CHAIN and re-checks every pair.

This file states the chip, the result, the digests, the date and the self-check. No speed is claimed. Product and company names are trademarks of their respective owners and are used to identify the hardware that was tested; this repository is not affiliated with, endorsed by or sponsored by any of them.
