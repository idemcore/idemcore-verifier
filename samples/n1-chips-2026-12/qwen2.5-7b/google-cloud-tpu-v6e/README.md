# Qwen2.5-7B-Instruct (N1) on Google Cloud TPU v6e

Per-position format v2 logs (digests only) of the three-prompt test set A:

* `T.*.log`: teacher-forced, 107 positions, CHAIN `d39cc208a23f86a03bb8516b6a0cc3ad17fa479e4c770d01e535459bf337b2b3`. All are contained position by position in the x86-64 CPU reference log [../x86-64-host-reference/s9_hostref_cpu.T.log](../x86-64-host-reference/s9_hostref_cpu.T.log).
* `G16.*.log`: greedy 16 tokens, 155 positions, CHAIN `9a27c60a1a64c101f5ac4f76e8393fc36f3a9ad995edcb3be92af7c48a232adf`. All are equal to each other and, position by position (155/155), to the x86-64 CPU reference log [../x86-64-host-reference/setA_hostref_cpu.G16.B8.log](../x86-64-host-reference/setA_hostref_cpu.G16.B8.log).

Measured 2026-12-15. Bit-identical to the pinned reference; no speed is claimed.
