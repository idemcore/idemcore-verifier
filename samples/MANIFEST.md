# Sample logs (format v2)

All files are format v2 (`FORMAT idemcore-log/v2`, SHA-256). Per-file
`CHAIN` values: [HASHES.tsv](HASHES.tsv). Pairs that must match:
[PAIRS.tsv](PAIRS.tsv). Re-issue status of earlier runs:
[../EVIDENCE.md](../EVIDENCE.md). Batched logs are gzip-compressed (`.log.gz`);
the verifier reads them directly.

| File | Kind | Model | Workload | Device | Rows |
|---|---|---|---|---|---|
| qwen2.5-0.5b-int8/x86_64.log | single | Qwen2.5-0.5B 8-bit | W3260 | x86-64 CPU | 3260 |
| qwen2.5-0.5b-int8/x86_64_run2.log | single | Qwen2.5-0.5B 8-bit | W3260 | x86-64 CPU, second run | 3260 |
| qwen2.5-0.5b-int8/x86_64_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | x86-64 CPU | 240 |
| qwen2.5-0.5b-int8/x86_64_sub240_run2.log | single | Qwen2.5-0.5B 8-bit | W240 | x86-64 CPU, second run | 240 |
| qwen2.5-7b-int8/x86_64.log | single | Qwen2.5-7B 8-bit | W512 | x86-64 CPU | 512 |
| qwen2.5-7b-int8/x86_64_run2.log | single | Qwen2.5-7B 8-bit | W512 | x86-64 CPU, second run | 512 |
| qwen2.5-7b-int8/x86_64_first64.log | single | Qwen2.5-7B 8-bit | W512 first 64 | x86-64 CPU | 64 |
| qwen2.5-7b-int4-g/x86_64.log | single | Qwen2.5-7B 4-bit g | W512 | x86-64 CPU | 512 |
| qwen2.5-7b-int4-g/x86_64_run2.log | single | Qwen2.5-7B 4-bit g | W512 | x86-64 CPU, second run | 512 |
| qwen2.5-7b-int4-g/x86_64_first128.log | single | Qwen2.5-7B 4-bit g | W512 first 128 | x86-64 CPU | 128 |
| qwen2.5-7b-4bit-h/x86_64.log | single | Qwen2.5-7B 4-bit h | W64 | x86-64 CPU | 64 |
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
| qwen2.5-0.5b-int8/android_fold5.log | single | Qwen2.5-0.5B 8-bit | W3260 | Galaxy Z Fold5 | 3260 |
| qwen2.5-0.5b-int8/android_fold5_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | Galaxy Z Fold5 | 240 |
| qwen2.5-0.5b-int8/nvidia_t4.log | single | Qwen2.5-0.5B 8-bit | W3260 | NVIDIA T4 | 3260 |
| qwen2.5-7b-4bit-h-seeded/nvidia_a10.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA A10 | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_a100.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA A100 80GB | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_b200.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA B200 180GB | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_h100.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA H100 80GB | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_h200.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA H200 141GB | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_l4.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA L4 24GB | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_l40s.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA L40S | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_rtx_pro_6000.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA RTX PRO 6000 Blackwell 96GB | 37800 |
| qwen2.5-7b-4bit-h/nvidia_a100.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA A100 80GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_b200.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA B200 180GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_h100.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H100 80GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_h200.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H200 141GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_l4.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA L4 24GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_3090.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 3090 24GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_4090.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 4090 24GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_5090.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 5090 32GB | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | 64 |
| qwen2.5-7b-int4-g/android_fold5_first128.log | single | Qwen2.5-7B 4-bit (g) | W128 | Galaxy Z Fold5 (run 1) | 128 |
| qwen2.5-7b-int4-g/android_fold5_first128_run2.log | single | Qwen2.5-7B 4-bit (g) | W128 | Galaxy Z Fold5 (run 2) | 128 |
| qwen2.5-7b-int4-g/android_fold5_first128_run3.log | single | Qwen2.5-7B 4-bit (g) | W128 | Galaxy Z Fold5 (run 3) | 128 |
| qwen2.5-7b-int4-g/nvidia_a10.log | single | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 512 |
| qwen2.5-7b-int8/nvidia_a10.log | single | Qwen2.5-7B 8-bit | W512 | NVIDIA A10 | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/nvidia_a100_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA A100 80GB | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/nvidia_a100_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA A100 80GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/nvidia_a100_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA A100 80GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/nvidia_a100_run04.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA A100 80GB | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/nvidia_b200_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA B200 180GB | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/nvidia_b200_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA B200 180GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/nvidia_b200_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA B200 180GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/nvidia_b200_run04.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA B200 180GB | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/nvidia_h100_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H100 80GB | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/nvidia_h100_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H100 80GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/nvidia_h100_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H100 80GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/nvidia_h100_run04.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H100 80GB | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/nvidia_h200_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H200 141GB | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/nvidia_h200_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H200 141GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/nvidia_h200_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H200 141GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/nvidia_h200_run04.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H200 141GB | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_l4/nvidia_l4_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA L4 24GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_l4/nvidia_l4_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA L4 24GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_l4/nvidia_l4_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA L4 24GB | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_4090/nvidia_rtx_4090_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 4090 24GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_4090/nvidia_rtx_4090_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 4090 24GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_4090/nvidia_rtx_4090_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 4090 24GB | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_5090/nvidia_rtx_5090_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 5090 32GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_5090/nvidia_rtx_5090_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 5090 32GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_5090/nvidia_rtx_5090_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 5090 32GB | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/nvidia_rtx_pro_6000_run04.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | 512 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run01.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 128 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run02.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 2048 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run03.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run04.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run05.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run06.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run07.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run08.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run09.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 1024 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run10.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 512 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run11.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run12.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run13.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run14.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run15.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run16.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run17.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run18.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run19.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/nvidia_a10_run20.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run01.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 128 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run02.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 2048 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run03.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run04.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run05.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run06.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run07.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run08.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run09.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 1024 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run10.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 512 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run11.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run12.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run13.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run14.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run15.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run16.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run17.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run18.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run19.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/nvidia_a10g_run20.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 4096 |
| gpt-oss-20b/x86_64.log | single | gpt-oss-20b (MoE) | W512 | x86-64 CPU | 512 |
| gpt-oss-120b/x86_64.log | single | gpt-oss-120b (MoE) | W512 | x86-64 CPU | 512 |
| qwen2.5-7b-int8/android_fold5_first64.log | single | Qwen2.5-7B 8-bit | W512 first 64 | Galaxy Z Fold5 | 64 |
| qwen2.5-0.5b-int8/windows_arm64_snapdragon_x_plus_sub240_run2.log | single | Qwen2.5-0.5B 8-bit | W240 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 240 |
| qwen2.5-0.5b-int8/windows_arm64_snapdragon_x_plus_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 240 |
| qwen2.5-0.5b-int8/windows_arm64_snapdragon_x_plus.log | single | Qwen2.5-0.5B 8-bit | W3260 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 3260 |
| qwen2.5-7b-int4-g/windows_arm64_snapdragon_x_plus_first128.log | single | Qwen2.5-7B 4-bit (g) | W128 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 128 |
| qwen2.5-0.5b-int8/android_fold5_sub240_run2.log | single | Qwen2.5-0.5B 8-bit | W240 | Galaxy Z Fold5 | 240 |
| qwen2.5-0.5b-int8/android_fold5_run2.log | single | Qwen2.5-0.5B 8-bit | W3260 | Galaxy Z Fold5 | 3260 |
| qwen2.5-0.5b-int8/amd_mi350x.log | single | Qwen2.5-0.5B 8-bit | W3260 | AMD Instinct MI350X 288GB | 3260 |
| qwen2.5-7b-int4-g/amd_mi350x.log | single | Qwen2.5-7B 4-bit g | W512 | AMD Instinct MI350X 288GB | 512 |
| qwen2.5-7b-4bit-h/amd_mi350x.log | single | Qwen2.5-7B 4-bit h | W64 | AMD Instinct MI350X 288GB | 64 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/amd_mi350x_run04.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | AMD Instinct MI350X 288GB | 512 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/amd_mi350x_run02.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | AMD Instinct MI350X 288GB | 2048 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/amd_mi350x_run03.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | AMD Instinct MI350X 288GB | 4096 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/amd_mi350x_run01.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64 | AMD Instinct MI350X 288GB | 8192 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/amd_mi350x_run01.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 128 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/amd_mi350x_run05.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 1024 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/amd_mi350x_run02.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 2048 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/amd_mi350x_run03.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 4096 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/amd_mi350x_run04.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 8192 |
| idemcore-27b/amd_mi350x_short.log | single | Idemcore 27B | test set 3 | AMD Instinct MI350X 288GB | 512 |
| idemcore-35b-moe/amd_mi350x_short.log | single | Idemcore 35B (MoE) | test set 3 | AMD Instinct MI350X 288GB | 512 |
| idemcore-27b/amd_mi350x_eval.log | single | Idemcore 27B | test set 2 | AMD Instinct MI350X 288GB | 2560 |
| idemcore-35b-moe/amd_mi350x_eval.log | single | Idemcore 35B (MoE) | test set 2 | AMD Instinct MI350X 288GB | 2560 |
| idemcore-27b/amd_mi350x_dec.log | single | Idemcore 27B | test set 1 | AMD Instinct MI350X 288GB | 2048 |
| idemcore-35b-moe/amd_mi350x_dec.log | single | Idemcore 35B (MoE) | test set 1 | AMD Instinct MI350X 288GB | 2048 |
| n1-v1.0-qwen3.8-27b/nvidia_h100.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA H100 80GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_h200.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA H200 141GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_a100.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA A100 80GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_rtx_pro_6000.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA RTX PRO 6000 Blackwell 96GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_rtx_5090.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA GeForce RTX 5090 32GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_b200.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA B200 180GB | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_l40s.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA L40S 48GB | 424 |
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

Workload `n1-27b-424`: a fixed test set of 8 payloads with 424 positions in total (payload `pi` 0–7), used for the Qwen3.8-27B logs of the N1 v1.0 engine. Each file in `n1-v1.0-qwen3.8-27b/` was captured on the chip it is named for (measured 2026-12-04); all seven are byte-identical and have one `CHAIN`.

213 logs, 990779 rows. AMD Instinct MI350X logs measured 2026-11-22. N1 v1.0 logs measured 2026-12-04. Twelve rows are the per-position format v2 logs of ten phones (four Google Pixel, five Samsung Galaxy with Exynos SoCs, one Motorola edge 40 with a MediaTek MT6891Z), measured 2026-12-14 to 2026-12-15, and of two AMD Radeon chips (see below), in `n1-chips-2026-12/qwen2.5-1.5b/` (Qwen2.5-1.5B-Instruct N1, workload q15_881), each equal to the Galaxy Z Fold5 log.

Workload series `n1-chips-2026-12` (N1, measured 2026-12-11 to 2026-12-14): logs of Qwen2.5-1.5B and Qwen2.5-7B-Instruct from AWS Trainium (trn1), AWS Inferentia2 (inf2), NVIDIA A10G, L4 and L40S (AWS), Galaxy Z Fold5 and a Windows 11 ARM64 laptop (Snapdragon X Plus). Reference logs are in `x86-64-host-reference` (an x86-64 CPU run on the host) or named for the device. 41 logs and 26 pairs are added.

AMD Radeon (measured 2026-12-15): `n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx7900xtx/q15_881.log` and `n1-chips-2026-12/qwen2.5-1.5b/amd-radeon-rx9070xt/q15_881.log` are the 881-position logs of Qwen2.5-1.5B (N1) on an AMD Radeon RX 7900 XTX and an AMD Radeon RX 9070 XT; both are identical in their rows to the Galaxy Z Fold5 log. 2 logs and 2 pairs are added; the samples now have 213 logs and 201 pairs in total.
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
| n1-chips-2026-12/qwen2.5-7b/x86-64-host-reference/x86-64-host-reference_run5.log | single | Qwen2.5-7B-Instruct (N1) | - | x86-64 CPU (host reference run) | 155 |
