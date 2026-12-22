# Llama 3.3 70B Instruct, NVIDIA H200 SXM, AMD Instinct MI300X VF and Google Cloud TPU v5e-8

Per-position logs (format v2, one SHA-256 digest pair per position, no timings, no host data) of
Llama 3.3 70B Instruct (`meta-llama/Llama-3.3-70B-Instruct`) on three devices: two GPUs from two vendors, and Google Cloud TPU v5e-8. Each device ran two prompt suites, and each suite
was repeated 3 times:

| Suite | Prompts | Positions | CHAIN |
|---|---|---|---|
| `suite6` | 6-prompt suite | 1790 | `8e2e76b814fe3879d5d5a1a2ca2e153f0878785a8f36330e5a4b5560a88d9f47` |
| `long3` | 3 long-context prompts | 8618 | `6f6eb95f8b619153e5cfe37de2601c61bdc4ccc1492f42c3df42fa26ef2bd1f4` |

| File | Chip | Suite | Repeat | Measured |
|---|---|---|---|---|
| nvidia_h200_sxm_suite6.log | NVIDIA H200 SXM | suite6 | 1 | 2026-12-22 |
| nvidia_h200_sxm_suite6_run2.log | NVIDIA H200 SXM | suite6 | 2 | 2026-12-22 |
| nvidia_h200_sxm_suite6_run3.log | NVIDIA H200 SXM | suite6 | 3 | 2026-12-22 |
| nvidia_h200_sxm_long3.log | NVIDIA H200 SXM | long3 | 1 | 2026-12-22 |
| nvidia_h200_sxm_long3_run2.log | NVIDIA H200 SXM | long3 | 2 | 2026-12-22 |
| nvidia_h200_sxm_long3_run3.log | NVIDIA H200 SXM | long3 | 3 | 2026-12-22 |
| amd_mi300x_vf_suite6.log | AMD Instinct MI300X VF | suite6 | 1 | 2026-12-22 |
| amd_mi300x_vf_suite6_run2.log | AMD Instinct MI300X VF | suite6 | 2 | 2026-12-22 |
| amd_mi300x_vf_suite6_run3.log | AMD Instinct MI300X VF | suite6 | 3 | 2026-12-22 |
| amd_mi300x_vf_long3.log | AMD Instinct MI300X VF | long3 | 1 | 2026-12-22 |
| amd_mi300x_vf_long3_run2.log | AMD Instinct MI300X VF | long3 | 2 | 2026-12-22 |
| amd_mi300x_vf_long3_run3.log | AMD Instinct MI300X VF | long3 | 3 | 2026-12-22 |
| google_cloud_tpu_v5e8_suite6.log | Google Cloud TPU v5e-8 | suite6 | 1 | 2026-12-22 |
| google_cloud_tpu_v5e8_suite6_run2.log | Google Cloud TPU v5e-8 | suite6 | 2 | 2026-12-22 |
| google_cloud_tpu_v5e8_suite6_run3.log | Google Cloud TPU v5e-8 | suite6 | 3 | 2026-12-22 |
| google_cloud_tpu_v5e8_long3.log | Google Cloud TPU v5e-8 | long3 | 1 | 2026-12-22 |
| google_cloud_tpu_v5e8_long3_run2.log | Google Cloud TPU v5e-8 | long3 | 2 | 2026-12-22 |
| google_cloud_tpu_v5e8_long3_run3.log | Google Cloud TPU v5e-8 | long3 | 3 | 2026-12-22 |

Result: **PASS**. 9/9 prompts, 3 repeats each, on all three devices. Within each suite, all 9 logs
(3 repeats each on NVIDIA H200 SXM, AMD Instinct MI300X VF and Google Cloud TPU v5e-8) are identical byte for byte
and have the same CHAIN.

Check: `make verify` from the repository root (the 18 logs and their pairs are listed in
[../HASHES.tsv](../HASHES.tsv) and [../PAIRS.tsv](../PAIRS.tsv)), or compare any two logs directly, for example

```
idemcore-verify compare samples/llama-3.3-70b-instruct/nvidia_h200_sxm_suite6.log samples/llama-3.3-70b-instruct/amd_mi300x_vf_suite6.log
idemcore-verify compare samples/llama-3.3-70b-instruct/nvidia_h200_sxm_long3.log samples/llama-3.3-70b-instruct/amd_mi300x_vf_long3.log
idemcore-verify compare samples/llama-3.3-70b-instruct/nvidia_h200_sxm_suite6.log samples/llama-3.3-70b-instruct/google_cloud_tpu_v5e8_suite6.log
idemcore-verify compare samples/llama-3.3-70b-instruct/nvidia_h200_sxm_long3.log samples/llama-3.3-70b-instruct/google_cloud_tpu_v5e8_long3.log
idemcore-verify check samples/llama-3.3-70b-instruct/amd_mi300x_vf_suite6_run3.log
idemcore-verify check samples/llama-3.3-70b-instruct/google_cloud_tpu_v5e8_long3_run3.log
```

Bit-identical across the three devices. No speed is claimed. Product names are trademarks of their owners; this repository is not affiliated with them.
