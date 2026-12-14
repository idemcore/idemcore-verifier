# Qwen2.5-7B-Instruct (N1) on Google Cloud TPU v6e

Per-position format v2 logs (digests only; no timings, no host data) of the three-prompt test set A at 8, 32, 64, 128 and 256 concurrent requests (set A plus duplicates):

* `T.B8.log` ... `T.B256.log`: teacher-forced, 107 positions, CHAIN `d39cc208...b2b3`. All are contained position by position in the x86-64 CPU reference log [../x86-64-host-reference/s9_hostref_cpu.T.log](../x86-64-host-reference/s9_hostref_cpu.T.log) and equal the Cloud TPU v5e logs.
* `G16.B8.log` ... `G16.B256.log`: greedy 16 tokens, 155 positions, CHAIN `9a27c60a...2adf`. All five are equal to each other and to the Cloud TPU v5e logs; they are also equal, position by position (155/155), to the x86-64 CPU reference log [../x86-64-host-reference/setA_hostref_cpu.G16.B8.log](../x86-64-host-reference/setA_hostref_cpu.G16.B8.log).

One Cloud TPU v6e chip, integer-only device path; a one-bit weight change was detected (negative control). Measured 2026-12-15. Bit-identical to the pinned reference; no speed is claimed.
