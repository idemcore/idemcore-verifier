# Qwen2.5-1.5B (N1) on Google Cloud TPU v6e

Per-position format v2 logs (digests only; no timings, no host data) of the eight pinned chat prompts, greedy 64 tokens, at 1, 8, 16 and 64 concurrent requests (G64.B1, G64.B8, G64.B16, G64.B64).
All four have 881 positions and the same CHAIN, `98b081eb...fe9d`, and equal the Galaxy Z Fold5 CPU log [../galaxy-z-fold5-cpu/q15_881.log](../galaxy-z-fold5-cpu/q15_881.log) position by position (`idemcore-verify samples` re-checks this).
One Cloud TPU v6e chip, integer-only device path; a one-bit weight change was detected (negative control). Measured 2026-12-15. Bit-identical to the pinned reference; no speed is claimed.
