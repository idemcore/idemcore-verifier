# Muse-Glimmer-1.5-30B, NVIDIA H100 NVL and AMD Instinct MI300X VF

Per-position logs (format v2, one SHA-256 digest pair per position, no timings, no host data) of
Muse-Glimmer-1.5-30B on two GPUs from two vendors. Each device ran two prompt suites, and each suite
was repeated 3 times:

| Suite | Prompts | Positions | CHAIN |
|---|---|---|---|
| `suite6` | 6-prompt suite | 4377 | `0e7cd9ae88ff2cad6bd38a765bc16b57bc744034a9e2842d099797c1be9895de` |
| `long3` | 3 long-context prompts | 8044 | `a573073d8afc43bfdfd86fef54db1e20c9d9eedc4bea835f7216bbb155916bc2` |

| File | Chip | Suite | Repeat | Measured |
|---|---|---|---|---|
| nvidia_h100_nvl_suite6.log | NVIDIA H100 NVL | suite6 | 1 | 2026-12-21 |
| nvidia_h100_nvl_suite6_run2.log | NVIDIA H100 NVL | suite6 | 2 | 2026-12-21 |
| nvidia_h100_nvl_suite6_run3.log | NVIDIA H100 NVL | suite6 | 3 | 2026-12-21 |
| nvidia_h100_nvl_long3.log | NVIDIA H100 NVL | long3 | 1 | 2026-12-21 |
| nvidia_h100_nvl_long3_run2.log | NVIDIA H100 NVL | long3 | 2 | 2026-12-21 |
| nvidia_h100_nvl_long3_run3.log | NVIDIA H100 NVL | long3 | 3 | 2026-12-21 |
| amd_mi300x_vf_suite6.log | AMD Instinct MI300X VF | suite6 | 1 | 2026-12-21 |
| amd_mi300x_vf_suite6_run2.log | AMD Instinct MI300X VF | suite6 | 2 | 2026-12-21 |
| amd_mi300x_vf_suite6_run3.log | AMD Instinct MI300X VF | suite6 | 3 | 2026-12-21 |
| amd_mi300x_vf_long3.log | AMD Instinct MI300X VF | long3 | 1 | 2026-12-21 |
| amd_mi300x_vf_long3_run2.log | AMD Instinct MI300X VF | long3 | 2 | 2026-12-21 |
| amd_mi300x_vf_long3_run3.log | AMD Instinct MI300X VF | long3 | 3 | 2026-12-21 |

Result: **PASS**. 9/9 prompts, 3 repeats each, on both devices. Within each suite, all 6 logs
(3 repeats on NVIDIA H100 NVL and 3 repeats on AMD Instinct MI300X VF) are identical byte for byte
and have the same CHAIN. Reference digest (SHA-256) of the model:
`b0d88aa251e89337fe6a252027a184a0696cecb07bb1e10bea1a1b04d20e3517`.

Check: `make verify` from the repository root (the 12 logs and their pairs are listed in
[../HASHES.tsv](../HASHES.tsv) and [../PAIRS.tsv](../PAIRS.tsv)), or compare any two logs directly, for example

```
idemcore-verify compare samples/muse-glimmer-1.5-30b/nvidia_h100_nvl_suite6.log samples/muse-glimmer-1.5-30b/amd_mi300x_vf_suite6.log
idemcore-verify compare samples/muse-glimmer-1.5-30b/nvidia_h100_nvl_long3.log samples/muse-glimmer-1.5-30b/amd_mi300x_vf_long3.log
idemcore-verify check samples/muse-glimmer-1.5-30b/amd_mi300x_vf_suite6_run3.log
```

Bit-identical across the two devices. No speed is claimed. Product names are trademarks of their owners; this repository is not affiliated with them.
