# N1 bit-match: Samsung Exynos (Galaxy A25 5G), Samsung Exynos (Galaxy A54 5G), Samsung Exynos (Galaxy A56 5G), Samsung Exynos (Galaxy S23 FE), Samsung Exynos (Galaxy S24)

Result: **PASS** (bit-identical to the pinned reference digests below).

| Field | Value |
|---|---|
| Chip | Samsung Exynos (Galaxy A25 5G); Samsung Exynos (Galaxy A54 5G); Samsung Exynos (Galaxy A56 5G); Samsung Exynos (Galaxy S23 FE); Samsung Exynos (Galaxy S24) |
| Result | PASS |
| Date | 2026-12-14/15 |

## Digests (SHA-256)

| What | SHA-256 |
|---|---|
| Qwen2.5-1.5B-Instruct N1 container (file) | `9d0eb0fa60d7f982b3b6607188456591c72f673f12f0c389643df6f817e19a40` |
| Qwen2.5-1.5B-Instruct N1 container integrity digest | `e046ed3371ed02cf687141219a41932f21d18f0a460bca387c9b5d34ebed7cfd` |
| Reference digest, Qwen2.5-1.5B all-prompts chain (pinned; the chip result equals it) | `98b081eb4beea0fb1ee95ed02b97b27b35cfc5755080cdb076bf580969c8fe9d` |

## How to self-verify

1. A run of the same container on your own device must give a chain digest equal to the reference digest above. Equal means bit-identical; any difference is a FAIL.
2. The per-position digest logs of this result are in `samples/`: [`samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a25-5g/q15_881.log`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a25-5g/q15_881.log), [`samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a54-5g/q15_881.log`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a54-5g/q15_881.log), [`samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a56-5g/q15_881.log`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a56-5g/q15_881.log), [`samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-s23-fe/q15_881.log`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-s23-fe/q15_881.log), [`samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-s24/q15_881.log`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-s24/q15_881.log). `make verify` (or `python3 -m idemcore_verify samples`) recomputes every published CHAIN and re-checks every pair.

This file states the chip, the result, the digests, the date and the self-check. No speed is claimed. Product and company names are trademarks of their respective owners and are used to identify the hardware that was tested; this repository is not affiliated with, endorsed by or sponsored by any of them.
