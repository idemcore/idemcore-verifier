# N1 bit-match: AMD Radeon RX 7900 XTX, AMD Radeon RX 9070 XT

Result: **PASS** (bit-identical to the pinned reference digests below).

| Field | Value |
|---|---|
| Chip | AMD Radeon RX 7900 XTX; AMD Radeon RX 9070 XT |
| Result | PASS |
| Date | 2026-12-15 |

## Digests (SHA-256)

| What | SHA-256 |
|---|---|
| Qwen2.5-0.5B test container q05 (file) | `d1c1a3df5f7f834642e31cd2405abb70af3f814b22f5c4fd6ad3a293ecf057f0` |
| Qwen2.5-0.5B test container q05g (file) | `e75a998feea69b5ce4a01881c36566398cf8004fb8b7a4d3eccc750990a432b4` |
| Reference digest, q05row (pinned; the chip result equals it) | `7915a20171e2412b6ddcdd348c2feb44fde4a0775f3267fe8d5808311b9bf4d1` |
| Reference digest, q05gur (pinned; the chip result equals it) | `050a1b87f75692e800798f4e12146424bf8403bec3a57179c9ee473befc97d49` |
| Qwen2.5-1.5B-Instruct N1 container integrity digest | `e046ed3371ed02cf687141219a41932f21d18f0a460bca387c9b5d34ebed7cfd` |
| Reference digest, Qwen2.5-1.5B all-prompts chain (pinned; the chip result equals it) | `98b081eb4beea0fb1ee95ed02b97b27b35cfc5755080cdb076bf580969c8fe9d` |

## How to self-verify

1. A run of the same container on your own device must give a chain digest equal to the reference digest above. Equal means bit-identical; any difference is a FAIL.
2. The per-position digest logs of this result are in `samples/`: [`samples/n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx7900xtx/q15_881.log`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx7900xtx/q15_881.log), [`samples/n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx9070xt/q15_881.log`](../../samples/n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx9070xt/q15_881.log). `make verify` (or `python3 -m idemcore_verify samples`) recomputes every published CHAIN and re-checks every pair.

This file states the chip, the result, the digests, the date and the self-check. No speed is claimed. Product and company names are trademarks of their respective owners and are used to identify the hardware that was tested; this repository is not affiliated with, endorsed by or sponsored by any of them.
