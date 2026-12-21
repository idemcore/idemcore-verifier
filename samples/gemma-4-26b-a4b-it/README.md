# Gemma 4 26B A4B IT, NVIDIA H100 NVL and AMD Instinct MI300X VF

Per-position logs (format v2, one SHA-256 digest pair per position, no timings, no host data) of
Gemma 4 26B A4B IT (`google/gemma-4-26B-A4B-it`) on two GPUs from two vendors. Each device ran two prompt suites, and each suite
was repeated 3 times:

| Suite | Prompts | Positions | CHAIN |
|---|---|---|---|
| `suite6` | 6-prompt suite | 1664 | `4039eb6bfb6493c057e1038677fdfb460d804b7158b0ebc35e889f34ce426cb5` |
| `long3` | 3 long-context prompts | 8551 | `a270554781681a45ce552d2b31b933b44987415b1295757cb077807959556eb6` |

| File | Chip | Suite | Repeat | Measured |
|---|---|---|---|---|
| nvidia_h100_nvl_suite6.log | NVIDIA H100 NVL | suite6 | 1 | 2026-12-21 |
| nvidia_h100_nvl_suite6_run2.log | NVIDIA H100 NVL | suite6 | 2 | 2026-12-21 |
| nvidia_h100_nvl_suite6_run3.log | NVIDIA H100 NVL | suite6 | 3 | 2026-12-21 |
| amd_mi300x_vf_suite6.log | AMD Instinct MI300X VF | suite6 | 1 | 2026-12-21 |
| amd_mi300x_vf_suite6_run2.log | AMD Instinct MI300X VF | suite6 | 2 | 2026-12-21 |
| amd_mi300x_vf_suite6_run3.log | AMD Instinct MI300X VF | suite6 | 3 | 2026-12-21 |
| nvidia_h100_nvl_long3.log | NVIDIA H100 NVL | long3 | 1 | 2026-12-21 |
| nvidia_h100_nvl_long3_run2.log | NVIDIA H100 NVL | long3 | 2 | 2026-12-21 |
| nvidia_h100_nvl_long3_run3.log | NVIDIA H100 NVL | long3 | 3 | 2026-12-21 |
| amd_mi300x_vf_long3.log | AMD Instinct MI300X VF | long3 | 1 | 2026-12-21 |
| amd_mi300x_vf_long3_run2.log | AMD Instinct MI300X VF | long3 | 2 | 2026-12-21 |
| amd_mi300x_vf_long3_run3.log | AMD Instinct MI300X VF | long3 | 3 | 2026-12-21 |

Result: **PASS**. 9/9 prompts, 3 repeats each, on both devices. Within each suite, all 6 logs
(3 repeats on NVIDIA H100 NVL and 3 repeats on AMD Instinct MI300X VF) are identical byte for byte
and have the same CHAIN. Reference digest (SHA-256) of the model:
`f70cf09301435c8b5580e744862d86958e5f96b948a0175ce1fc4e8dd760e4f1`.

Check: `make verify` from the repository root (the 12 logs and their pairs are listed in
[../HASHES.tsv](../HASHES.tsv) and [../PAIRS.tsv](../PAIRS.tsv)), or compare any two logs directly, for example

```
idemcore-verify compare samples/gemma-4-26b-a4b-it/nvidia_h100_nvl_suite6.log samples/gemma-4-26b-a4b-it/amd_mi300x_vf_suite6.log
idemcore-verify compare samples/gemma-4-26b-a4b-it/nvidia_h100_nvl_long3.log samples/gemma-4-26b-a4b-it/amd_mi300x_vf_long3.log
idemcore-verify check samples/gemma-4-26b-a4b-it/amd_mi300x_vf_suite6_run3.log
```

Bit-identical across the two devices. No speed is claimed. Product names are trademarks of their owners; this repository is not affiliated with them.
