# Sample logs (format v2)

All files are format v2 (`FORMAT idemcore-log/v2`, SHA-256). Per-file
`CHAIN` values: [HASHES.tsv](HASHES.tsv). Pairs that must match:
[PAIRS.tsv](PAIRS.tsv). Re-issue status of earlier runs:
[../EVIDENCE.md](../EVIDENCE.md). Multi-sequence logs (kind `batch`, in `multi-sequence/`) are gzip-compressed (`.log.gz`);
the verifier reads them directly. Model variants (a) to (d) of Qwen2.5-7B, and (a) of Qwen2.5-0.5B, are distinct published model builds; the folder suffixes use the same letters.

Totals: **313 logs and 334 pairs**. `make verify` (or `python3 -m idemcore_verify samples`) recomputes every `CHAIN` and re-checks every pair.

| File | Kind | Model | Workload | Device | Positions |
|---|---|---|---|---|---|
| qwen2.5-0.5b-a/x86_64.log | single | Qwen2.5-0.5B (a) | W3260 | x86-64 host | 3260 |
| qwen2.5-0.5b-a/x86_64_run2.log | single | Qwen2.5-0.5B (a) | W3260 | x86-64 host, second run | 3260 |
| qwen2.5-0.5b-a/x86_64_sub240.log | single | Qwen2.5-0.5B (a) | W240 | x86-64 host | 240 |
| qwen2.5-0.5b-a/x86_64_sub240_run2.log | single | Qwen2.5-0.5B (a) | W240 | x86-64 host, second run | 240 |
| qwen2.5-7b-a/x86_64.log | single | Qwen2.5-7B (a) | W512 | x86-64 host | 512 |
| qwen2.5-7b-a/x86_64_run2.log | single | Qwen2.5-7B (a) | W512 | x86-64 host, second run | 512 |
| qwen2.5-7b-a/x86_64_first64.log | single | Qwen2.5-7B (a) | W512 first 64 | x86-64 host | 64 |
| qwen2.5-7b-b/x86_64.log | single | Qwen2.5-7B (b) | W512 | x86-64 host | 512 |
| qwen2.5-7b-b/x86_64_run2.log | single | Qwen2.5-7B (b) | W512 | x86-64 host, second run | 512 |
| qwen2.5-7b-b/x86_64_first128.log | single | Qwen2.5-7B (b) | W512 first 128 | x86-64 host | 128 |
| qwen2.5-7b-c/x86_64.log | single | Qwen2.5-7B (c) | W64 | x86-64 host | 64 |
| gpt-oss-120b/nvidia_h100.log | single | gpt-oss-120b (MoE) | W512 | NVIDIA H100 80GB | 512 |
| gpt-oss-20b/nvidia_l40s.log | single | gpt-oss-20b (MoE) | W512 | NVIDIA L40S | 512 |
| idemcore-27b/nvidia_a100_dec.log | single | Idemcore 27B | test set 1 | NVIDIA A100 80GB | 2048 |
| idemcore-27b/nvidia_a100_eval.log | single | Idemcore 27B | test set 2 | NVIDIA A100 80GB | 2560 |
| idemcore-27b/nvidia_a100_short.log | single | Idemcore 27B | test set 3 | NVIDIA A100 80GB | 512 |
| idemcore-27b/nvidia_h200_dec.log | single | Idemcore 27B | test set 1 | NVIDIA H200 141GB | 2048 |
| idemcore-27b/nvidia_h200_eval.log | single | Idemcore 27B | test set 2 | NVIDIA H200 141GB | 2560 |
| idemcore-27b/nvidia_h200_short.log | single | Idemcore 27B | test set 3 | NVIDIA H200 141GB | 512 |
| idemcore-27b/nvidia_rtx_3090_dec.log | single | Idemcore 27B | test set 1 | NVIDIA GeForce RTX 3090 24GB | 2048 |
| idemcore-27b/nvidia_rtx_3090_eval.log | single | Idemcore 27B | test set 2 | NVIDIA GeForce RTX 3090 24GB | 2560 |
| idemcore-27b/nvidia_rtx_3090_short.log | single | Idemcore 27B | test set 3 | NVIDIA GeForce RTX 3090 24GB | 512 |
| idemcore-27b/nvidia_rtx_5090_dec.log | single | Idemcore 27B | test set 1 | NVIDIA GeForce RTX 5090 32GB | 2048 |
| idemcore-27b/nvidia_rtx_5090_eval.log | single | Idemcore 27B | test set 2 | NVIDIA GeForce RTX 5090 32GB | 2560 |
| idemcore-27b/nvidia_rtx_5090_short.log | single | Idemcore 27B | test set 3 | NVIDIA GeForce RTX 5090 32GB | 512 |
| idemcore-35b-moe/nvidia_a100_dec.log | single | Idemcore 35B (MoE) | test set 1 | NVIDIA A100 80GB | 2048 |
| idemcore-35b-moe/nvidia_a100_eval.log | single | Idemcore 35B (MoE) | test set 2 | NVIDIA A100 80GB | 2560 |
| idemcore-35b-moe/nvidia_a100_short.log | single | Idemcore 35B (MoE) | test set 3 | NVIDIA A100 80GB | 512 |
| qwen2.5-0.5b-a/android_fold5.log | single | Qwen2.5-0.5B (a) | W3260 | Galaxy Z Fold5 | 3260 |
| qwen2.5-0.5b-a/android_fold5_sub240.log | single | Qwen2.5-0.5B (a) | W240 | Galaxy Z Fold5 | 240 |
| qwen2.5-0.5b-a/nvidia_t4.log | single | Qwen2.5-0.5B (a) | W3260 | NVIDIA T4 | 3260 |
| qwen2.5-7b-d/nvidia_a10.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA A10 | 37800 |
| qwen2.5-7b-d/nvidia_a100.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA A100 80GB | 37800 |
| qwen2.5-7b-d/nvidia_b200.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA B200 180GB | 37800 |
| qwen2.5-7b-d/nvidia_h100.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA H100 80GB | 37800 |
| qwen2.5-7b-d/nvidia_h200.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA H200 141GB | 37800 |
| qwen2.5-7b-d/nvidia_l4.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA L4 24GB | 37800 |
| qwen2.5-7b-d/nvidia_l40s.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA L40S | 37800 |
| qwen2.5-7b-d/nvidia_rtx_pro_6000.log | single | Qwen2.5-7B (d) | W256gen | NVIDIA RTX PRO 6000 Blackwell 96GB | 37800 |
| qwen2.5-7b-c/nvidia_a100.log | single | Qwen2.5-7B (c) | W64 | NVIDIA A100 80GB | 64 |
| qwen2.5-7b-c/nvidia_b200.log | single | Qwen2.5-7B (c) | W64 | NVIDIA B200 180GB | 64 |
| qwen2.5-7b-c/nvidia_h100.log | single | Qwen2.5-7B (c) | W64 | NVIDIA H100 80GB | 64 |
| qwen2.5-7b-c/nvidia_h200.log | single | Qwen2.5-7B (c) | W64 | NVIDIA H200 141GB | 64 |
| qwen2.5-7b-c/nvidia_l4.log | single | Qwen2.5-7B (c) | W64 | NVIDIA L4 24GB | 64 |
| qwen2.5-7b-c/nvidia_rtx_3090.log | single | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 3090 24GB | 64 |
| qwen2.5-7b-c/nvidia_rtx_4090.log | single | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 4090 24GB | 64 |
| qwen2.5-7b-c/nvidia_rtx_5090.log | single | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 5090 32GB | 64 |
| qwen2.5-7b-c/nvidia_rtx_pro_6000.log | single | Qwen2.5-7B (c) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | 64 |
| qwen2.5-7b-b/android_fold5_first128.log | single | Qwen2.5-7B (b) | W128 | Galaxy Z Fold5 (run 1) | 128 |
| qwen2.5-7b-b/android_fold5_first128_run2.log | single | Qwen2.5-7B (b) | W128 | Galaxy Z Fold5 (run 2) | 128 |
| qwen2.5-7b-b/android_fold5_first128_run3.log | single | Qwen2.5-7B (b) | W128 | Galaxy Z Fold5 (run 3) | 128 |
| qwen2.5-7b-b/nvidia_a10.log | single | Qwen2.5-7B (b) | W512 | NVIDIA A10 | 512 |
| qwen2.5-7b-a/nvidia_a10.log | single | Qwen2.5-7B (a) | W512 | NVIDIA A10 | 512 |
| multi-sequence/qwen2.5-7b-c/nvidia_a100/nvidia_a100_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA A100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_a100/nvidia_a100_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA A100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_a100/nvidia_a100_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA A100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_a100/nvidia_a100_run04.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA A100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_b200/nvidia_b200_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA B200 180GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_b200/nvidia_b200_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA B200 180GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_b200/nvidia_b200_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA B200 180GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_b200/nvidia_b200_run04.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA B200 180GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h100/nvidia_h100_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h100/nvidia_h100_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h100/nvidia_h100_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h100/nvidia_h100_run04.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H100 80GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h200/nvidia_h200_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H200 141GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h200/nvidia_h200_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H200 141GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h200/nvidia_h200_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H200 141GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_h200/nvidia_h200_run04.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA H200 141GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_l4/nvidia_l4_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA L4 24GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_l4/nvidia_l4_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA L4 24GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_l4/nvidia_l4_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA L4 24GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_4090/nvidia_rtx_4090_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 4090 24GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_4090/nvidia_rtx_4090_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 4090 24GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_4090/nvidia_rtx_4090_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 4090 24GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_5090/nvidia_rtx_5090_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 5090 32GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_5090/nvidia_rtx_5090_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 5090 32GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_5090/nvidia_rtx_5090_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA GeForce RTX 5090 32GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | - |
| multi-sequence/qwen2.5-7b-c/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run04.log.gz | batch | Qwen2.5-7B (c) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run01.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run02.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run03.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run04.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run05.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run06.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run07.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run08.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run09.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run10.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run11.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run12.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run13.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run14.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run15.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run16.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run17.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run18.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run19.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10/nvidia_a10_run20.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10 | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run01.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run02.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run03.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run04.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run05.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run06.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run07.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run08.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run09.log.gz | batch | Qwen2.5-7B (b) | W128 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run10.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run11.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run12.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run13.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run14.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run15.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run16.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run17.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run18.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run19.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| multi-sequence/qwen2.5-7b-b/nvidia_a10g/nvidia_a10g_run20.log.gz | batch | Qwen2.5-7B (b) | W512 | NVIDIA A10G | - |
| gpt-oss-20b/x86_64.log | single | gpt-oss-20b (MoE) | W512 | x86-64 host | 512 |
| qwen2.5-7b-a/android_fold5_first64.log | single | Qwen2.5-7B (a) | W512 first 64 | Galaxy Z Fold5 | 64 |
| qwen2.5-0.5b-a/windows_arm64_snapdragon_x_plus_sub240_run2.log | single | Qwen2.5-0.5B (a) | W240 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 240 |
| qwen2.5-0.5b-a/windows_arm64_snapdragon_x_plus_sub240.log | single | Qwen2.5-0.5B (a) | W240 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 240 |
| qwen2.5-0.5b-a/windows_arm64_snapdragon_x_plus.log | single | Qwen2.5-0.5B (a) | W3260 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 3260 |
| qwen2.5-7b-b/windows_arm64_snapdragon_x_plus_first128.log | single | Qwen2.5-7B (b) | W128 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 128 |
| gpt-oss-120b/x86_64.log | single | gpt-oss-120b (MoE) | W512 | x86-64 host | 512 |
| qwen2.5-0.5b-a/android_fold5_sub240_run2.log | single | Qwen2.5-0.5B (a) | W240 | Galaxy Z Fold5 | 240 |
| qwen2.5-0.5b-a/android_fold5_run2.log | single | Qwen2.5-0.5B (a) | W3260 | Galaxy Z Fold5 | 3260 |
| qwen2.5-0.5b-a/amd_mi350x.log | single | Qwen2.5-0.5B (a) | W3260 | AMD Instinct MI350X | 3260 |
| qwen2.5-7b-b/amd_mi350x.log | single | Qwen2.5-7B (b) | W512 | AMD Instinct MI350X | 512 |
| qwen2.5-7b-c/amd_mi350x.log | single | Qwen2.5-7B (c) | W64 | AMD Instinct MI350X | 64 |
| multi-sequence/qwen2.5-7b-c/amd_mi350x/amd_mi350x_run04.log.gz | batch | Qwen2.5-7B (c) | W64 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-c/amd_mi350x/amd_mi350x_run02.log.gz | batch | Qwen2.5-7B (c) | W64 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-c/amd_mi350x/amd_mi350x_run03.log.gz | batch | Qwen2.5-7B (c) | W64 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-c/amd_mi350x/amd_mi350x_run01.log.gz | batch | Qwen2.5-7B (c) | W64 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-b/amd_mi350x/amd_mi350x_run01.log.gz | batch | Qwen2.5-7B (b) | W128 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-b/amd_mi350x/amd_mi350x_run05.log.gz | batch | Qwen2.5-7B (b) | W128 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-b/amd_mi350x/amd_mi350x_run02.log.gz | batch | Qwen2.5-7B (b) | W128 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-b/amd_mi350x/amd_mi350x_run03.log.gz | batch | Qwen2.5-7B (b) | W128 | AMD Instinct MI350X | - |
| multi-sequence/qwen2.5-7b-b/amd_mi350x/amd_mi350x_run04.log.gz | batch | Qwen2.5-7B (b) | W128 | AMD Instinct MI350X | - |
| idemcore-27b/amd_mi350x_short.log | single | Idemcore 27B | test set 3 | AMD Instinct MI350X | 512 |
| idemcore-35b-moe/amd_mi350x_short.log | single | Idemcore 35B (MoE) | test set 3 | AMD Instinct MI350X | 512 |
| idemcore-27b/amd_mi350x_eval.log | single | Idemcore 27B | test set 2 | AMD Instinct MI350X | 2560 |
| idemcore-35b-moe/amd_mi350x_eval.log | single | Idemcore 35B (MoE) | test set 2 | AMD Instinct MI350X | 2560 |
| idemcore-27b/amd_mi350x_dec.log | single | Idemcore 27B | test set 1 | AMD Instinct MI350X | 2048 |
| idemcore-35b-moe/amd_mi350x_dec.log | single | Idemcore 35B (MoE) | test set 1 | AMD Instinct MI350X | 2048 |
| n1-v1.0-qwen3.8-27b/nvidia_h100.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA H100 80GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_h200.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA H200 141GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_a100.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA A100 80GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_rtx_pro_6000.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA RTX PRO 6000 Blackwell 96GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_rtx_5090.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA GeForce RTX 5090 32GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_b200.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA B200 180GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_l40s.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA L40S 48GB | 424 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-inferentia2/aws-inferentia2_run1.log | single | Qwen2.5-1.5B (N1) | - | AWS Inferentia2 (inf2) | 2048 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-inferentia2/aws-inferentia2_run2.log | single | Qwen2.5-1.5B (N1) | - | AWS Inferentia2 (inf2) | 2048 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-inferentia2/aws-inferentia2_run3.log | single | Qwen2.5-1.5B (N1) | - | AWS Inferentia2 (inf2) | 2040 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-inferentia2/aws-inferentia2_run4.log | single | Qwen2.5-1.5B (N1) | - | AWS Inferentia2 (inf2) | 2048 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-trainium-trn1/aws-trainium-trn1_run1.log | single | Qwen2.5-1.5B (N1) | - | AWS Trainium (trn1) | 110 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-trainium-trn1/aws-trainium-trn1_run2.log | single | Qwen2.5-1.5B (N1) | - | AWS Trainium (trn1) | 105 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-trainium-trn1/aws-trainium-trn1_run3.log | single | Qwen2.5-1.5B (N1) | - | AWS Trainium (trn1) | 472 |
| n1-chips-2026-12/qwen2.5-1.5b/aws-trainium-trn1/aws-trainium-trn1_run4.log | single | Qwen2.5-1.5B (N1) | - | AWS Trainium (trn1) | 480 |
| n1-chips-2026-12/qwen2.5-1.5b/galaxy-z-fold5-snapdragon8gen2/q15_881_run1.log | single | Qwen2.5-1.5B (N1) | q15_881 | Galaxy Z Fold5 | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/galaxy-z-fold5-snapdragon8gen2/q15_881_run2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Galaxy Z Fold5 (Snapdragon 8 Gen 2) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/galaxy-z-fold5-snapdragon8gen2/q15_881_run3.log | single | Qwen2.5-1.5B (N1) | q15_881 | Galaxy Z Fold5 | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/nvidia-a10g-aws/nvidia-a10g-aws_run1.log | single | Qwen2.5-1.5B (N1) | - | NVIDIA A10G 24GB (AWS g5) | 110 |
| n1-chips-2026-12/qwen2.5-1.5b/nvidia-a10g-aws/nvidia-a10g-aws_run2.log | single | Qwen2.5-1.5B (N1) | - | NVIDIA A10G 24GB (AWS g5) | 105 |
| n1-chips-2026-12/qwen2.5-1.5b/nvidia-a10g-aws/nvidia-a10g-aws_run3.log | single | Qwen2.5-1.5B (N1) | - | NVIDIA A10G 24GB (AWS g5) | 472 |
| n1-chips-2026-12/qwen2.5-1.5b/nvidia-a10g-aws/nvidia-a10g-aws_run4.log | single | Qwen2.5-1.5B (N1) | - | NVIDIA A10G 24GB (AWS g5) | 480 |
| n1-chips-2026-12/qwen2.5-1.5b/snapdragon-x-plus/q15_881_run1.log | single | Qwen2.5-1.5B (N1) | q15_881 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/snapdragon-x-plus/q15_881_run2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/x86-64-host-reference/x86-64-host-reference_run1.log | single | Qwen2.5-1.5B (N1) | - | x86-64 host (reference run) | 110 |
| n1-chips-2026-12/qwen2.5-1.5b/x86-64-host-reference/x86-64-host-reference_run2.log | single | Qwen2.5-1.5B (N1) | - | x86-64 host (reference run) | 105 |
| n1-chips-2026-12/qwen2.5-1.5b/x86-64-host-reference/x86-64-host-reference_run3.log | single | Qwen2.5-1.5B (N1) | - | x86-64 host (reference run) | 472 |
| n1-chips-2026-12/qwen2.5-1.5b/x86-64-host-reference/x86-64-host-reference_run4.log | single | Qwen2.5-1.5B (N1) | - | x86-64 host (reference run) | 480 |
| n1-chips-2026-12/qwen2.5-1.5b/x86-64-host-reference/x86-64-host-reference_run5.log | single | Qwen2.5-1.5B (N1) | - | x86-64 host (reference run) | 2048 |
| n1-chips-2026-12/qwen2.5-1.5b/x86-64-host-reference/x86-64-host-reference_run6.log | single | Qwen2.5-1.5B (N1) | - | x86-64 host (reference run) | 2040 |
| n1-chips-2026-12/qwen2.5-1.5b/x86-64-host-reference/x86-64-host-reference_run7.log | single | Qwen2.5-1.5B (N1) | - | x86-64 host (reference run) | 2048 |
| n1-chips-2026-12/qwen2.5-7b/aws-inferentia2/aws-inferentia2_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | AWS Inferentia2 (inf2) | 3072 |
| n1-chips-2026-12/qwen2.5-7b/aws-inferentia2/aws-inferentia2_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | AWS Inferentia2 (inf2) | 3024 |
| n1-chips-2026-12/qwen2.5-7b/aws-trainium-trn1/aws-trainium-trn1_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | AWS Trainium (trn1) | 1464 |
| n1-chips-2026-12/qwen2.5-7b/aws-trainium-trn1/aws-trainium-trn1_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | AWS Trainium (trn1) | 1416 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-a10g-aws/nvidia-a10g-aws_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA A10G 24GB (AWS g5) | 45 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-a10g-aws/nvidia-a10g-aws_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA A10G 24GB (AWS g5) | 57 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-a10g-aws/nvidia-a10g-aws_run3.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA A10G 24GB (AWS g5) | 53 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-l4-aws/nvidia-l4-aws_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA L4 24GB (AWS g6) | 45 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-l4-aws/nvidia-l4-aws_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA L4 24GB (AWS g6) | 57 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-l4-aws/nvidia-l4-aws_run3.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA L4 24GB (AWS g6) | 53 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-l40s-aws/nvidia-l40s-aws_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA L40S 48GB (AWS g6e) | 45 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-l40s-aws/nvidia-l40s-aws_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA L40S 48GB (AWS g6e) | 57 |
| n1-chips-2026-12/qwen2.5-7b/nvidia-l40s-aws/nvidia-l40s-aws_run3.log | single | Qwen2.5-7B-Instruct (N1) | - | NVIDIA L40S 48GB (AWS g6e) | 53 |
| n1-chips-2026-12/qwen2.5-7b/x86-64-host-reference/x86-64-host-reference_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | x86-64 host (reference run) | 1464 |
| n1-chips-2026-12/qwen2.5-7b/x86-64-host-reference/x86-64-host-reference_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | x86-64 host (reference run) | 1416 |
| n1-chips-2026-12/qwen2.5-7b/x86-64-host-reference/x86-64-host-reference_run3.log | single | Qwen2.5-7B-Instruct (N1) | - | x86-64 host (reference run) | 3072 |
| n1-chips-2026-12/qwen2.5-7b/x86-64-host-reference/x86-64-host-reference_run4.log | single | Qwen2.5-7B-Instruct (N1) | - | x86-64 host (reference run) | 3024 |
| n1-v1.0-qwen3.8-27b/amd_mi350x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | AMD Instinct MI350X | 424 |
| n1-v1.0-qwen3.8-27b/amd_mi300x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | AMD Instinct MI300X | 424 |
| n1-v1.0-qwen3.8-27b-qual512/amd_mi350x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-qual512 | AMD Instinct MI350X | 4096 |
| n1-v1.0-qwen3.8-27b-qual512/amd_mi300x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-qual512 | AMD Instinct MI300X | 4096 |
| n1-chips-2026-12/qwen2.5-1.5b/google-tensor-pixel6-oriole/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 6 (Tensor G1) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-tensor-pixel7-panther/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 7 (Tensor G2) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-tensor-pixel8pro-husky/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 8 Pro (Tensor G3) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-tensor-pixel9-tokay/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 9 (Tensor G4) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/mediatek-mt6891z/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Motorola edge 40 (MediaTek MT6891Z) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a25-5g/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy A25 5G SM-A256U1 (Exynos SoC, reported as s5e8825) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a54-5g/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy A54 5G SM-A546U (Exynos 1380) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-a56-5g/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy A56 5G SM-A566E (Exynos 1580) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-s23-fe/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy S23 FE SM-S711N (Exynos 2200) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/samsung-exynos-galaxy-s24/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy S24 SM-S921N (Exynos SoC, reported as s5e9945) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx7900xtx/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | AMD Radeon RX 7900 XTX (RDNA3) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx9070xt/q15_881.log | single | Qwen2.5-1.5B (N1) | q15_881 | AMD Radeon RX 9070 XT (RDNA4) | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e/google-cloud-tpu-v5e_run1.log | single | Qwen2.5-1.5B (N1) | - | Google Cloud TPU v5e | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e/google-cloud-tpu-v5e_run3.log | single | Qwen2.5-1.5B (N1) | - | Google Cloud TPU v5e | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e/google-cloud-tpu-v5e_run2.log | single | Qwen2.5-1.5B (N1) | - | Google Cloud TPU v5e | 881 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/google-cloud-tpu-v5e_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v5e | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/google-cloud-tpu-v5e_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v5e | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/google-cloud-tpu-v5e_run4.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v5e | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/google-cloud-tpu-v5e_run3.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v5e | 107 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run1.log | single | Qwen2.5-1.5B (N1) | - | Google Cloud TPU v6e | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run4.log | single | Qwen2.5-1.5B (N1) | - | Google Cloud TPU v6e | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run2.log | single | Qwen2.5-1.5B (N1) | - | Google Cloud TPU v6e | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run3.log | single | Qwen2.5-1.5B (N1) | - | Google Cloud TPU v6e | 881 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run5.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run3.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run4.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run1.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run2.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run10.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run8.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run9.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run6.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/google-cloud-tpu-v6e_run7.log | single | Qwen2.5-7B-Instruct (N1) | - | Google Cloud TPU v6e | 107 |
| n1-chips-2026-12/qwen2.5-7b/x86-64-host-reference/x86-64-host-reference_run5.log | single | Qwen2.5-7B-Instruct (N1) | - | x86-64 host (reference run) | 155 |

Notes:

* Workload `n1-27b-424`: a fixed test set of 8 payloads with 424 positions in total (payload `pi` 0-7), used for the Qwen3.8-27B logs of the N1 v1.0 engine (measured 2026-12-04). All seven logs in `n1-v1.0-qwen3.8-27b/` are byte-identical and have one `CHAIN`; the two AMD logs equal the NVIDIA H100 log position by position.
* AMD Instinct MI350X logs were measured on 2026-11-22; Instinct MI300X logs on 2026-12-05.
* Series `n1-chips-2026-12` (N1): logs of Qwen2.5-1.5B and Qwen2.5-7B-Instruct from AWS Trainium (trn1), AWS Inferentia2 (inf2), NVIDIA A10G, L4 and L40S (AWS), Google Cloud TPU v5e and v6e, Galaxy Z Fold5, a Windows 11 ARM64 laptop (Snapdragon X Plus), ten phones (four Google Pixel, five Samsung Galaxy, one Motorola edge 40 with a MediaTek MT6891Z) and two AMD Radeon cards, measured 2026-12-11 to 2026-12-15. Reference logs are in `x86-64-host-reference`. The 881-position Qwen2.5-1.5B logs all have the same `CHAIN`.
| muse-glimmer-1.5-30b/nvidia_h100_nvl_suite6.log | single | Muse-Glimmer-1.5-30B | 6-prompt suite | NVIDIA H100 NVL | 4377 |
| muse-glimmer-1.5-30b/nvidia_h100_nvl_suite6_run2.log | single | Muse-Glimmer-1.5-30B | 6-prompt suite | NVIDIA H100 NVL, repeat 2 | 4377 |
| muse-glimmer-1.5-30b/nvidia_h100_nvl_suite6_run3.log | single | Muse-Glimmer-1.5-30B | 6-prompt suite | NVIDIA H100 NVL, repeat 3 | 4377 |
| muse-glimmer-1.5-30b/amd_mi300x_vf_suite6.log | single | Muse-Glimmer-1.5-30B | 6-prompt suite | AMD Instinct MI300X VF | 4377 |
| muse-glimmer-1.5-30b/amd_mi300x_vf_suite6_run2.log | single | Muse-Glimmer-1.5-30B | 6-prompt suite | AMD Instinct MI300X VF, repeat 2 | 4377 |
| muse-glimmer-1.5-30b/amd_mi300x_vf_suite6_run3.log | single | Muse-Glimmer-1.5-30B | 6-prompt suite | AMD Instinct MI300X VF, repeat 3 | 4377 |
| muse-glimmer-1.5-30b/nvidia_h100_nvl_long3.log | single | Muse-Glimmer-1.5-30B | 3 long-context prompts | NVIDIA H100 NVL | 8044 |
| muse-glimmer-1.5-30b/nvidia_h100_nvl_long3_run2.log | single | Muse-Glimmer-1.5-30B | 3 long-context prompts | NVIDIA H100 NVL, repeat 2 | 8044 |
| muse-glimmer-1.5-30b/nvidia_h100_nvl_long3_run3.log | single | Muse-Glimmer-1.5-30B | 3 long-context prompts | NVIDIA H100 NVL, repeat 3 | 8044 |
| muse-glimmer-1.5-30b/amd_mi300x_vf_long3.log | single | Muse-Glimmer-1.5-30B | 3 long-context prompts | AMD Instinct MI300X VF | 8044 |
| muse-glimmer-1.5-30b/amd_mi300x_vf_long3_run2.log | single | Muse-Glimmer-1.5-30B | 3 long-context prompts | AMD Instinct MI300X VF, repeat 2 | 8044 |
| muse-glimmer-1.5-30b/amd_mi300x_vf_long3_run3.log | single | Muse-Glimmer-1.5-30B | 3 long-context prompts | AMD Instinct MI300X VF, repeat 3 | 8044 |
| gemma-4-31b-it/nvidia_h100_nvl_suite6.log | single | Gemma 4 31B IT | 6-prompt suite | NVIDIA H100 NVL | 1664 |
| gemma-4-31b-it/nvidia_h100_nvl_suite6_run2.log | single | Gemma 4 31B IT | 6-prompt suite | NVIDIA H100 NVL, repeat 2 | 1664 |
| gemma-4-31b-it/nvidia_h100_nvl_suite6_run3.log | single | Gemma 4 31B IT | 6-prompt suite | NVIDIA H100 NVL, repeat 3 | 1664 |
| gemma-4-31b-it/amd_mi300x_vf_suite6.log | single | Gemma 4 31B IT | 6-prompt suite | AMD Instinct MI300X VF | 1664 |
| gemma-4-31b-it/amd_mi300x_vf_suite6_run2.log | single | Gemma 4 31B IT | 6-prompt suite | AMD Instinct MI300X VF, repeat 2 | 1664 |
| gemma-4-31b-it/amd_mi300x_vf_suite6_run3.log | single | Gemma 4 31B IT | 6-prompt suite | AMD Instinct MI300X VF, repeat 3 | 1664 |
| gemma-4-31b-it/nvidia_h100_nvl_long3.log | single | Gemma 4 31B IT | 3 long-context prompts | NVIDIA H100 NVL | 8551 |
| gemma-4-31b-it/nvidia_h100_nvl_long3_run2.log | single | Gemma 4 31B IT | 3 long-context prompts | NVIDIA H100 NVL, repeat 2 | 8551 |
| gemma-4-31b-it/nvidia_h100_nvl_long3_run3.log | single | Gemma 4 31B IT | 3 long-context prompts | NVIDIA H100 NVL, repeat 3 | 8551 |
| gemma-4-31b-it/amd_mi300x_vf_long3.log | single | Gemma 4 31B IT | 3 long-context prompts | AMD Instinct MI300X VF | 8551 |
| gemma-4-31b-it/amd_mi300x_vf_long3_run2.log | single | Gemma 4 31B IT | 3 long-context prompts | AMD Instinct MI300X VF, repeat 2 | 8551 |
| gemma-4-31b-it/amd_mi300x_vf_long3_run3.log | single | Gemma 4 31B IT | 3 long-context prompts | AMD Instinct MI300X VF, repeat 3 | 8551 |
| gemma-4-26b-a4b-it/nvidia_h100_nvl_suite6.log | single | Gemma 4 26B A4B IT | 6-prompt suite | NVIDIA H100 NVL | 1664 |
| gemma-4-26b-a4b-it/nvidia_h100_nvl_suite6_run2.log | single | Gemma 4 26B A4B IT | 6-prompt suite | NVIDIA H100 NVL, repeat 2 | 1664 |
| gemma-4-26b-a4b-it/nvidia_h100_nvl_suite6_run3.log | single | Gemma 4 26B A4B IT | 6-prompt suite | NVIDIA H100 NVL, repeat 3 | 1664 |
| gemma-4-26b-a4b-it/amd_mi300x_vf_suite6.log | single | Gemma 4 26B A4B IT | 6-prompt suite | AMD Instinct MI300X VF | 1664 |
| gemma-4-26b-a4b-it/amd_mi300x_vf_suite6_run2.log | single | Gemma 4 26B A4B IT | 6-prompt suite | AMD Instinct MI300X VF, repeat 2 | 1664 |
| gemma-4-26b-a4b-it/amd_mi300x_vf_suite6_run3.log | single | Gemma 4 26B A4B IT | 6-prompt suite | AMD Instinct MI300X VF, repeat 3 | 1664 |
| gemma-4-26b-a4b-it/nvidia_h100_nvl_long3.log | single | Gemma 4 26B A4B IT | 3 long-context prompts | NVIDIA H100 NVL | 8551 |
| gemma-4-26b-a4b-it/nvidia_h100_nvl_long3_run2.log | single | Gemma 4 26B A4B IT | 3 long-context prompts | NVIDIA H100 NVL, repeat 2 | 8551 |
| gemma-4-26b-a4b-it/nvidia_h100_nvl_long3_run3.log | single | Gemma 4 26B A4B IT | 3 long-context prompts | NVIDIA H100 NVL, repeat 3 | 8551 |
| gemma-4-26b-a4b-it/amd_mi300x_vf_long3.log | single | Gemma 4 26B A4B IT | 3 long-context prompts | AMD Instinct MI300X VF | 8551 |
| gemma-4-26b-a4b-it/amd_mi300x_vf_long3_run2.log | single | Gemma 4 26B A4B IT | 3 long-context prompts | AMD Instinct MI300X VF, repeat 2 | 8551 |
| gemma-4-26b-a4b-it/amd_mi300x_vf_long3_run3.log | single | Gemma 4 26B A4B IT | 3 long-context prompts | AMD Instinct MI300X VF, repeat 3 | 8551 |
| gemma-4-31b-it/google_cloud_tpu_v5e_suite6.log | single | Gemma 4 31B IT | 6-prompt suite | Google Cloud TPU v5e | 1664 |
| gemma-4-31b-it/google_cloud_tpu_v5e_suite6_run2.log | single | Gemma 4 31B IT | 6-prompt suite | Google Cloud TPU v5e, repeat 2 | 1664 |
| gemma-4-31b-it/google_cloud_tpu_v5e_suite6_run3.log | single | Gemma 4 31B IT | 6-prompt suite | Google Cloud TPU v5e, repeat 3 | 1664 |
| gemma-4-31b-it/google_cloud_tpu_v5e_long3.log | single | Gemma 4 31B IT | 3 long-context prompts | Google Cloud TPU v5e | 8551 |
| gemma-4-31b-it/google_cloud_tpu_v5e_long3_run2.log | single | Gemma 4 31B IT | 3 long-context prompts | Google Cloud TPU v5e, repeat 2 | 8551 |
| gemma-4-31b-it/google_cloud_tpu_v5e_long3_run3.log | single | Gemma 4 31B IT | 3 long-context prompts | Google Cloud TPU v5e, repeat 3 | 8551 |
| llama-3.1-8b-instruct/nvidia_h100_nvl_suite6.log | single | Llama 3.1 8B Instruct | 6-prompt suite | NVIDIA H100 NVL | 1790 |
| llama-3.1-8b-instruct/nvidia_h100_nvl_suite6_run2.log | single | Llama 3.1 8B Instruct | 6-prompt suite | NVIDIA H100 NVL, repeat 2 | 1790 |
| llama-3.1-8b-instruct/nvidia_h100_nvl_suite6_run3.log | single | Llama 3.1 8B Instruct | 6-prompt suite | NVIDIA H100 NVL, repeat 3 | 1790 |
| llama-3.1-8b-instruct/amd_mi300x_vf_suite6.log | single | Llama 3.1 8B Instruct | 6-prompt suite | AMD Instinct MI300X VF | 1790 |
| llama-3.1-8b-instruct/amd_mi300x_vf_suite6_run2.log | single | Llama 3.1 8B Instruct | 6-prompt suite | AMD Instinct MI300X VF, repeat 2 | 1790 |
| llama-3.1-8b-instruct/amd_mi300x_vf_suite6_run3.log | single | Llama 3.1 8B Instruct | 6-prompt suite | AMD Instinct MI300X VF, repeat 3 | 1790 |
| llama-3.1-8b-instruct/google_cloud_tpu_v5e_suite6.log | single | Llama 3.1 8B Instruct | 6-prompt suite | Google Cloud TPU v5e | 1790 |
| llama-3.1-8b-instruct/google_cloud_tpu_v5e_suite6_run2.log | single | Llama 3.1 8B Instruct | 6-prompt suite | Google Cloud TPU v5e, repeat 2 | 1790 |
| llama-3.1-8b-instruct/google_cloud_tpu_v5e_suite6_run3.log | single | Llama 3.1 8B Instruct | 6-prompt suite | Google Cloud TPU v5e, repeat 3 | 1790 |
| llama-3.1-8b-instruct/nvidia_h100_nvl_long3.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | NVIDIA H100 NVL | 8618 |
| llama-3.1-8b-instruct/nvidia_h100_nvl_long3_run2.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | NVIDIA H100 NVL, repeat 2 | 8618 |
| llama-3.1-8b-instruct/nvidia_h100_nvl_long3_run3.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | NVIDIA H100 NVL, repeat 3 | 8618 |
| llama-3.1-8b-instruct/amd_mi300x_vf_long3.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | AMD Instinct MI300X VF | 8618 |
| llama-3.1-8b-instruct/amd_mi300x_vf_long3_run2.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | AMD Instinct MI300X VF, repeat 2 | 8618 |
| llama-3.1-8b-instruct/amd_mi300x_vf_long3_run3.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | AMD Instinct MI300X VF, repeat 3 | 8618 |
| llama-3.1-8b-instruct/google_cloud_tpu_v5e_long3.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | Google Cloud TPU v5e | 8618 |
| llama-3.1-8b-instruct/google_cloud_tpu_v5e_long3_run2.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | Google Cloud TPU v5e, repeat 2 | 8618 |
| llama-3.1-8b-instruct/google_cloud_tpu_v5e_long3_run3.log | single | Llama 3.1 8B Instruct | 3 long-context prompts | Google Cloud TPU v5e, repeat 3 | 8618 |
| llama-3.3-70b-instruct/nvidia_h200_sxm_suite6.log | single | Llama 3.3 70B Instruct | 6-prompt suite | NVIDIA H200 SXM | 1790 |
| llama-3.3-70b-instruct/nvidia_h200_sxm_suite6_run2.log | single | Llama 3.3 70B Instruct | 6-prompt suite | NVIDIA H200 SXM, repeat 2 | 1790 |
| llama-3.3-70b-instruct/nvidia_h200_sxm_suite6_run3.log | single | Llama 3.3 70B Instruct | 6-prompt suite | NVIDIA H200 SXM, repeat 3 | 1790 |
| llama-3.3-70b-instruct/amd_mi300x_vf_suite6.log | single | Llama 3.3 70B Instruct | 6-prompt suite | AMD Instinct MI300X VF | 1790 |
| llama-3.3-70b-instruct/amd_mi300x_vf_suite6_run2.log | single | Llama 3.3 70B Instruct | 6-prompt suite | AMD Instinct MI300X VF, repeat 2 | 1790 |
| llama-3.3-70b-instruct/amd_mi300x_vf_suite6_run3.log | single | Llama 3.3 70B Instruct | 6-prompt suite | AMD Instinct MI300X VF, repeat 3 | 1790 |
| llama-3.3-70b-instruct/google_cloud_tpu_v5e8_suite6.log | single | Llama 3.3 70B Instruct | 6-prompt suite | Google Cloud TPU v5e-8 | 1790 |
| llama-3.3-70b-instruct/google_cloud_tpu_v5e8_suite6_run2.log | single | Llama 3.3 70B Instruct | 6-prompt suite | Google Cloud TPU v5e-8, repeat 2 | 1790 |
| llama-3.3-70b-instruct/google_cloud_tpu_v5e8_suite6_run3.log | single | Llama 3.3 70B Instruct | 6-prompt suite | Google Cloud TPU v5e-8, repeat 3 | 1790 |
| llama-3.3-70b-instruct/nvidia_h200_sxm_long3.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | NVIDIA H200 SXM | 8618 |
| llama-3.3-70b-instruct/nvidia_h200_sxm_long3_run2.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | NVIDIA H200 SXM, repeat 2 | 8618 |
| llama-3.3-70b-instruct/nvidia_h200_sxm_long3_run3.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | NVIDIA H200 SXM, repeat 3 | 8618 |
| llama-3.3-70b-instruct/amd_mi300x_vf_long3.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | AMD Instinct MI300X VF | 8618 |
| llama-3.3-70b-instruct/amd_mi300x_vf_long3_run2.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | AMD Instinct MI300X VF, repeat 2 | 8618 |
| llama-3.3-70b-instruct/amd_mi300x_vf_long3_run3.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | AMD Instinct MI300X VF, repeat 3 | 8618 |
| llama-3.3-70b-instruct/google_cloud_tpu_v5e8_long3.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | Google Cloud TPU v5e-8 | 8618 |
| llama-3.3-70b-instruct/google_cloud_tpu_v5e8_long3_run2.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | Google Cloud TPU v5e-8, repeat 2 | 8618 |
| llama-3.3-70b-instruct/google_cloud_tpu_v5e8_long3_run3.log | single | Llama 3.3 70B Instruct | 3 long-context prompts | Google Cloud TPU v5e-8, repeat 3 | 8618 |
