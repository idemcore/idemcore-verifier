# Llama 3.1 8B Instruct, NVIDIA H100 NVL, AMD Instinct MI300X VF and Google Cloud TPU v5e

Per-position logs (format v2, one SHA-256 digest pair per position, no timings, no host data) of
Llama 3.1 8B Instruct (`meta-llama/Llama-3.1-8B-Instruct`) on three devices: two GPUs from two vendors, and Google Cloud TPU v5e. Each device ran two prompt suites, and each suite
was repeated 3 times:

| Suite | Prompts | Positions | CHAIN |
|---|---|---|---|
| `suite6` | 6-prompt suite | 1790 | `7efec0a8da2d5a02ad07db6b623b70febff31b26b95901ec286c15019b9f1b0c` |
| `long3` | 3 long-context prompts | 8618 | `f1f62aa0691e7460b62917ea8de79da4b178dbb803de87315a547da69afa79df` |

| File | Chip | Suite | Repeat | Measured |
|---|---|---|---|---|
| nvidia_h100_nvl_suite6.log | NVIDIA H100 NVL | suite6 | 1 | 2026-12-22 |
| nvidia_h100_nvl_suite6_run2.log | NVIDIA H100 NVL | suite6 | 2 | 2026-12-22 |
| nvidia_h100_nvl_suite6_run3.log | NVIDIA H100 NVL | suite6 | 3 | 2026-12-22 |
| nvidia_h100_nvl_long3.log | NVIDIA H100 NVL | long3 | 1 | 2026-12-22 |
| nvidia_h100_nvl_long3_run2.log | NVIDIA H100 NVL | long3 | 2 | 2026-12-22 |
| nvidia_h100_nvl_long3_run3.log | NVIDIA H100 NVL | long3 | 3 | 2026-12-22 |
| amd_mi300x_vf_suite6.log | AMD Instinct MI300X VF | suite6 | 1 | 2026-12-22 |
| amd_mi300x_vf_suite6_run2.log | AMD Instinct MI300X VF | suite6 | 2 | 2026-12-22 |
| amd_mi300x_vf_suite6_run3.log | AMD Instinct MI300X VF | suite6 | 3 | 2026-12-22 |
| amd_mi300x_vf_long3.log | AMD Instinct MI300X VF | long3 | 1 | 2026-12-22 |
| amd_mi300x_vf_long3_run2.log | AMD Instinct MI300X VF | long3 | 2 | 2026-12-22 |
| amd_mi300x_vf_long3_run3.log | AMD Instinct MI300X VF | long3 | 3 | 2026-12-22 |
| google_cloud_tpu_v5e_suite6.log | Google Cloud TPU v5e | suite6 | 1 | 2026-12-22 |
| google_cloud_tpu_v5e_suite6_run2.log | Google Cloud TPU v5e | suite6 | 2 | 2026-12-22 |
| google_cloud_tpu_v5e_suite6_run3.log | Google Cloud TPU v5e | suite6 | 3 | 2026-12-22 |
| google_cloud_tpu_v5e_long3.log | Google Cloud TPU v5e | long3 | 1 | 2026-12-22 |
| google_cloud_tpu_v5e_long3_run2.log | Google Cloud TPU v5e | long3 | 2 | 2026-12-22 |
| google_cloud_tpu_v5e_long3_run3.log | Google Cloud TPU v5e | long3 | 3 | 2026-12-22 |

Result: **PASS**. 9/9 prompts, 3 repeats each, on all three devices. Within each suite, all 9 logs
(3 repeats each on NVIDIA H100 NVL, AMD Instinct MI300X VF and Google Cloud TPU v5e) are identical byte for byte
and have the same CHAIN.

Check: `make verify` from the repository root (the 18 logs and their pairs are listed in
[../HASHES.tsv](../HASHES.tsv) and [../PAIRS.tsv](../PAIRS.tsv)), or compare any two logs directly, for example

```
idemcore-verify compare samples/llama-3.1-8b-instruct/nvidia_h100_nvl_suite6.log samples/llama-3.1-8b-instruct/amd_mi300x_vf_suite6.log
idemcore-verify compare samples/llama-3.1-8b-instruct/nvidia_h100_nvl_long3.log samples/llama-3.1-8b-instruct/amd_mi300x_vf_long3.log
idemcore-verify compare samples/llama-3.1-8b-instruct/nvidia_h100_nvl_suite6.log samples/llama-3.1-8b-instruct/google_cloud_tpu_v5e_suite6.log
idemcore-verify compare samples/llama-3.1-8b-instruct/nvidia_h100_nvl_long3.log samples/llama-3.1-8b-instruct/google_cloud_tpu_v5e_long3.log
idemcore-verify check samples/llama-3.1-8b-instruct/amd_mi300x_vf_suite6_run3.log
idemcore-verify check samples/llama-3.1-8b-instruct/google_cloud_tpu_v5e_long3_run3.log
```

Bit-identical across the three devices. No speed is claimed. Product names are trademarks of their owners; this repository is not affiliated with them.
