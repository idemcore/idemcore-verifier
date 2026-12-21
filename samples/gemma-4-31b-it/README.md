# Gemma 4 31B IT, NVIDIA H100 NVL, AMD Instinct MI300X VF and Google Cloud TPU v5e

Per-position logs (format v2, one SHA-256 digest pair per position, no timings, no host data) of
Gemma 4 31B IT (`google/gemma-4-31B-it`) on three devices: two GPUs from two vendors, and Google Cloud TPU v5e. Each device ran two prompt suites, and each suite
was repeated 3 times:

| Suite | Prompts | Positions | CHAIN |
|---|---|---|---|
| `suite6` | 6-prompt suite | 1664 | `1f5ebf80db81f9a26796664a9cf776ed17132767f7c7ce336bdd6fd83b811f9b` |
| `long3` | 3 long-context prompts | 8551 | `bb7b110a4a745d0d369baf0bdbfcad5bf65a2d6d03a17f0f2e4d54b93cff69af` |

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
| google_cloud_tpu_v5e_suite6.log | Google Cloud TPU v5e | suite6 | 1 | 2026-12-21 |
| google_cloud_tpu_v5e_suite6_run2.log | Google Cloud TPU v5e | suite6 | 2 | 2026-12-21 |
| google_cloud_tpu_v5e_suite6_run3.log | Google Cloud TPU v5e | suite6 | 3 | 2026-12-21 |
| google_cloud_tpu_v5e_long3.log | Google Cloud TPU v5e | long3 | 1 | 2026-12-22 |
| google_cloud_tpu_v5e_long3_run2.log | Google Cloud TPU v5e | long3 | 2 | 2026-12-22 |
| google_cloud_tpu_v5e_long3_run3.log | Google Cloud TPU v5e | long3 | 3 | 2026-12-22 |

Result: **PASS**. 9/9 prompts, 3 repeats each, on all three devices. Within each suite, all 9 logs
(3 repeats each on NVIDIA H100 NVL, AMD Instinct MI300X VF and Google Cloud TPU v5e) are identical byte for byte
and have the same CHAIN. Reference digest (SHA-256) of the model:
`29340cafc8487bf71a5ba0fcff85ad860293495874d2421520b84b1d29291798`.

Check: `make verify` from the repository root (the 18 logs and their pairs are listed in
[../HASHES.tsv](../HASHES.tsv) and [../PAIRS.tsv](../PAIRS.tsv)), or compare any two logs directly, for example

```
idemcore-verify compare samples/gemma-4-31b-it/nvidia_h100_nvl_suite6.log samples/gemma-4-31b-it/amd_mi300x_vf_suite6.log
idemcore-verify compare samples/gemma-4-31b-it/nvidia_h100_nvl_long3.log samples/gemma-4-31b-it/amd_mi300x_vf_long3.log
idemcore-verify compare samples/gemma-4-31b-it/nvidia_h100_nvl_suite6.log samples/gemma-4-31b-it/google_cloud_tpu_v5e_suite6.log
idemcore-verify compare samples/gemma-4-31b-it/nvidia_h100_nvl_long3.log samples/gemma-4-31b-it/google_cloud_tpu_v5e_long3.log
idemcore-verify check samples/gemma-4-31b-it/amd_mi300x_vf_suite6_run3.log
idemcore-verify check samples/gemma-4-31b-it/google_cloud_tpu_v5e_long3_run3.log
```

Bit-identical across the three devices. No speed is claimed. Product names are trademarks of their owners; this repository is not affiliated with them.
