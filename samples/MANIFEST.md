# Sample logs (format v2)

All files are format v2 (`FORMAT idemcore-log/v2`, SHA-256). Per-file
`CHAIN` values: [HASHES.tsv](HASHES.tsv). Pairs that must match:
[PAIRS.tsv](PAIRS.tsv). Re-issue status of earlier runs:
[../EVIDENCE.md](../EVIDENCE.md). Batched logs are gzip-compressed (`.log.gz`);
the verifier reads them directly.

| File | Kind | Model | Workload | Device | Batch | Schedule | Rows |
|---|---|---|---|---|---|---|---|
| qwen2.5-0.5b-int8/x86_64.log | single | Qwen2.5-0.5B 8-bit | W3260 | x86-64 CPU | 1 | - | 3260 |
| qwen2.5-0.5b-int8/x86_64_run2.log | single | Qwen2.5-0.5B 8-bit | W3260 | x86-64 CPU, second run | 1 | - | 3260 |
| qwen2.5-0.5b-int8/x86_64_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | x86-64 CPU | 1 | - | 240 |
| qwen2.5-0.5b-int8/x86_64_sub240_run2.log | single | Qwen2.5-0.5B 8-bit | W240 | x86-64 CPU, second run | 1 | - | 240 |
| qwen2.5-7b-int8/x86_64.log | single | Qwen2.5-7B 8-bit | W512 | x86-64 CPU | 1 | - | 512 |
| qwen2.5-7b-int8/x86_64_run2.log | single | Qwen2.5-7B 8-bit | W512 | x86-64 CPU, second run | 1 | - | 512 |
| qwen2.5-7b-int8/x86_64_first64.log | single | Qwen2.5-7B 8-bit | W512 first 64 | x86-64 CPU | 1 | - | 64 |
| qwen2.5-7b-int4-g/x86_64.log | single | Qwen2.5-7B 4-bit g | W512 | x86-64 CPU | 1 | - | 512 |
| qwen2.5-7b-int4-g/x86_64_run2.log | single | Qwen2.5-7B 4-bit g | W512 | x86-64 CPU, second run | 1 | - | 512 |
| qwen2.5-7b-int4-g/x86_64_first128.log | single | Qwen2.5-7B 4-bit g | W512 first 128 | x86-64 CPU | 1 | - | 128 |
| qwen2.5-7b-4bit-h/x86_64.log | single | Qwen2.5-7B 4-bit h | W64 | x86-64 CPU | 1 | - | 64 |
| gpt-oss-120b/nvidia_h100.log | single | gpt-oss-120b (MoE) | W512 | NVIDIA H100 80GB | 1 | - | 512 |
| gpt-oss-20b/nvidia_l40s.log | single | gpt-oss-20b (MoE) | W512 | NVIDIA L40S | 1 | - | 512 |
| idemcore-27b/nvidia_a100_dec.log | single | Idemcore 27B | D32x64 | NVIDIA A100 80GB | 1 | - | 2048 |
| idemcore-27b/nvidia_a100_eval.log | single | Idemcore 27B | E4x128+1x2048 | NVIDIA A100 80GB | 1 | - | 2560 |
| idemcore-27b/nvidia_a100_short.log | single | Idemcore 27B | S4x128 | NVIDIA A100 80GB | 1 | - | 512 |
| idemcore-27b/nvidia_h200_dec.log | single | Idemcore 27B | D32x64 | NVIDIA H200 141GB | 1 | - | 2048 |
| idemcore-27b/nvidia_h200_eval.log | single | Idemcore 27B | E4x128+1x2048 | NVIDIA H200 141GB | 1 | - | 2560 |
| idemcore-27b/nvidia_h200_short.log | single | Idemcore 27B | S4x128 | NVIDIA H200 141GB | 1 | - | 512 |
| idemcore-27b/nvidia_rtx_3090_dec.log | single | Idemcore 27B | D32x64 | NVIDIA GeForce RTX 3090 24GB | 1 | - | 2048 |
| idemcore-27b/nvidia_rtx_3090_eval.log | single | Idemcore 27B | E4x128+1x2048 | NVIDIA GeForce RTX 3090 24GB | 1 | - | 2560 |
| idemcore-27b/nvidia_rtx_3090_short.log | single | Idemcore 27B | S4x128 | NVIDIA GeForce RTX 3090 24GB | 1 | - | 512 |
| idemcore-27b/nvidia_rtx_5090_dec.log | single | Idemcore 27B | D32x64 | NVIDIA GeForce RTX 5090 32GB | 1 | - | 2048 |
| idemcore-27b/nvidia_rtx_5090_eval.log | single | Idemcore 27B | E4x128+1x2048 | NVIDIA GeForce RTX 5090 32GB | 1 | - | 2560 |
| idemcore-27b/nvidia_rtx_5090_short.log | single | Idemcore 27B | S4x128 | NVIDIA GeForce RTX 5090 32GB | 1 | - | 512 |
| idemcore-35b-moe/nvidia_a100_dec.log | single | Idemcore 35B (MoE) | D32x64 | NVIDIA A100 80GB | 1 | - | 2048 |
| idemcore-35b-moe/nvidia_a100_eval.log | single | Idemcore 35B (MoE) | E4x128+1x2048 | NVIDIA A100 80GB | 1 | - | 2560 |
| idemcore-35b-moe/nvidia_a100_short.log | single | Idemcore 35B (MoE) | S4x128 | NVIDIA A100 80GB | 1 | - | 512 |
| qwen2.5-0.5b-int8/android_fold5.log | single | Qwen2.5-0.5B 8-bit | W3260 | Galaxy Z Fold5 | 1 | - | 3260 |
| qwen2.5-0.5b-int8/android_fold5_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | Galaxy Z Fold5 | 1 | - | 240 |
| qwen2.5-0.5b-int8/nvidia_t4.log | single | Qwen2.5-0.5B 8-bit | W3260 | NVIDIA T4 | 1 | - | 3260 |
| qwen2.5-7b-4bit-h-seeded/nvidia_a10.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA A10 | 1 | - | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_a100.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA A100 80GB | 1 | - | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_b200.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA B200 180GB | 1 | - | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_h100.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA H100 80GB | 1 | - | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_h200.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA H200 141GB | 1 | - | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_l4.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA L4 24GB | 1 | - | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_l40s.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA L40S | 1 | - | 37800 |
| qwen2.5-7b-4bit-h-seeded/nvidia_rtx_pro_6000.log | single | Qwen2.5-7B 4-bit (h) | W256gen | NVIDIA RTX PRO 6000 Blackwell 96GB | 1 | - | 37800 |
| qwen2.5-7b-4bit-h/nvidia_a100.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA A100 80GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_b200.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA B200 180GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_h100.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H100 80GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_h200.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA H200 141GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_l4.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA L4 24GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_3090.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 3090 24GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_4090.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 4090 24GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_5090.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA GeForce RTX 5090 32GB | 1 | - | 64 |
| qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000.log | single | Qwen2.5-7B 4-bit (h) | W64 | NVIDIA RTX PRO 6000 Blackwell 96GB | 1 | - | 64 |
| qwen2.5-7b-int4-g/android_fold5_first128.log | single | Qwen2.5-7B 4-bit (g) | W128 | Galaxy Z Fold5, 4 big cores (first run) | 1 | - | 128 |
| qwen2.5-7b-int4-g/android_fold5_first128_pathA.log | single | Qwen2.5-7B 4-bit (g) | W128 | Galaxy Z Fold5, 4 big cores, repeat run 1 | 1 | - | 128 |
| qwen2.5-7b-int4-g/android_fold5_first128_pathB.log | single | Qwen2.5-7B 4-bit (g) | W128 | Galaxy Z Fold5, 4 big cores, repeat run 2 | 1 | - | 128 |
| qwen2.5-7b-int4-g/nvidia_a10.log | single | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 1 | - | 512 |
| qwen2.5-7b-int8/nvidia_a10.log | single | Qwen2.5-7B 8-bit | W512 | NVIDIA A10 | 1 | - | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/s64_b128.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA A100 80GB | 128 | in order | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA A100 80GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA A100 80GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_a100/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA A100 80GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/s64_b128.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA B200 180GB | 128 | in order | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA B200 180GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA B200 180GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_b200/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA B200 180GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/s64_b128.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H100 80GB | 128 | in order | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H100 80GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H100 80GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_h100/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H100 80GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/s64_b128.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H200 141GB | 128 | in order | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H200 141GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H200 141GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_h200/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA H200 141GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_l4/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA L4 24GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_l4/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA L4 24GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_l4/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA L4 24GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_4090/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA GeForce RTX 4090 24GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_4090/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA GeForce RTX 4090 24GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_4090/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA GeForce RTX 4090 24GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_5090/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA GeForce RTX 5090 32GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_5090/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA GeForce RTX 5090 32GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_5090/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA GeForce RTX 5090 32GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/s64_b128.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA RTX PRO 6000 Blackwell 96GB | 128 | in order | 8192 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA RTX PRO 6000 Blackwell 96GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA RTX PRO 6000 Blackwell 96GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/nvidia_rtx_pro_6000/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | NVIDIA RTX PRO 6000 Blackwell 96GB | 8 | in order | 512 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b1.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 1 | in order | 128 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b16.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 16 | in order | 2048 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b32.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 32 | in order | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b32_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 32 | shuffled slots | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b32_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 32 | staggered joins | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b64.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 64 | in order | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b64_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 64 | shuffled slots | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b64_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 64 | staggered joins | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w128_b8.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10 | 8 | in order | 1024 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b1.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 1 | in order | 512 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b16.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 16 | in order | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b16_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 16 | shuffled slots | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b16_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 16 | staggered joins | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b32.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 32 | in order | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b32_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 32 | shuffled slots | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b32_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 32 | staggered joins | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b64.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 64 | in order | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b64_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 64 | shuffled slots | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b64_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 64 | staggered joins | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10/w512_b8.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10 | 8 | in order | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b1.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 1 | in order | 128 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b16.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 16 | in order | 2048 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b32.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 32 | in order | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b32_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 32 | shuffled slots | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b32_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 32 | staggered joins | 4096 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b64.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 64 | in order | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b64_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 64 | shuffled slots | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b64_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 64 | staggered joins | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w128_b8.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | NVIDIA A10G | 8 | in order | 1024 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b1.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 1 | in order | 512 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b16.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 16 | in order | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b16_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 16 | shuffled slots | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b16_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 16 | staggered joins | 8192 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b32.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 32 | in order | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b32_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 32 | shuffled slots | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b32_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 32 | staggered joins | 16384 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b64.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 64 | in order | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b64_shuffled.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 64 | shuffled slots | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b64_staggered.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 64 | staggered joins | 32768 |
| batched/qwen2.5-7b-int4-g/nvidia_a10g/w512_b8.log.gz | batch | Qwen2.5-7B 4-bit (g) | W512 | NVIDIA A10G | 8 | in order | 4096 |
| gpt-oss-20b/x86_64.log | single | gpt-oss-20b (MoE) | W512 | x86-64 CPU | 1 | - | 512 |
| gpt-oss-120b/x86_64.log | single | gpt-oss-120b (MoE) | W512 | x86-64 CPU, 16 cores | 1 | - | 512 |
| qwen2.5-7b-int8/android_fold5_first64.log | single | Qwen2.5-7B 8-bit | W512 first 64 | Galaxy Z Fold5 | 1 | - | 64 |
| qwen2.5-0.5b-int8/windows_arm64_cpu_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | Windows 11 ARM64 laptop (Snapdragon X Plus) CPU | 1 | - | 240 |
| qwen2.5-0.5b-int8/windows_arm64_adreno_x1_85_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 1 | - | 240 |
| qwen2.5-0.5b-int8/windows_arm64_adreno_x1_85.log | single | Qwen2.5-0.5B 8-bit | W3260 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 1 | - | 3260 |
| qwen2.5-7b-int4-g/windows_arm64_adreno_x1_85_first128.log | single | Qwen2.5-7B 4-bit (g) | W128 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 1 | - | 128 |
| qwen2.5-0.5b-int8/android_fold5_hexagon_npu_sub240.log | single | Qwen2.5-0.5B 8-bit | W240 | Galaxy Z Fold5 | 1 | - | 240 |
| qwen2.5-0.5b-int8/android_fold5_hexagon_npu.log | single | Qwen2.5-0.5B 8-bit | W3260 | Galaxy Z Fold5 | 1 | - | 3260 |
| qwen2.5-0.5b-int8/amd_mi350x.log | single | Qwen2.5-0.5B 8-bit | W3260 | AMD Instinct MI350X 288GB | 1 | - | 3260 |
| qwen2.5-7b-int4-g/amd_mi350x.log | single | Qwen2.5-7B 4-bit g | W512 | AMD Instinct MI350X 288GB | 1 | - | 512 |
| qwen2.5-7b-4bit-h/amd_mi350x.log | single | Qwen2.5-7B 4-bit h | W64 | AMD Instinct MI350X 288GB | 1 | - | 64 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/s64_b8.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | AMD Instinct MI350X 288GB | 8 | in order | 512 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/s64_b32.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | AMD Instinct MI350X 288GB | 32 | in order | 2048 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/s64_b64.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | AMD Instinct MI350X 288GB | 64 | in order | 4096 |
| batched/qwen2.5-7b-4bit-h/amd_mi350x/s64_b128.log.gz | batch | Qwen2.5-7B 4-bit (h) | W64xB | AMD Instinct MI350X 288GB | 128 | in order | 8192 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/w128_b1.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 1 | in order | 128 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/w128_b8.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 8 | in order | 1024 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/w128_b16.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 16 | in order | 2048 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/w128_b32.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 32 | in order | 4096 |
| batched/qwen2.5-7b-int4-g/amd_mi350x/w128_b64.log.gz | batch | Qwen2.5-7B 4-bit (g) | W128 | AMD Instinct MI350X 288GB | 64 | in order | 8192 |
| idemcore-27b/amd_mi350x_short.log | single | Idemcore 27B | S4x128 | AMD Instinct MI350X 288GB | 1 | - | 512 |
| idemcore-35b-moe/amd_mi350x_short.log | single | Idemcore 35B (MoE) | S4x128 | AMD Instinct MI350X 288GB | 1 | - | 512 |
| idemcore-27b/amd_mi350x_eval.log | single | Idemcore 27B | E4x128+1x2048 | AMD Instinct MI350X 288GB | 1 | - | 2560 |
| idemcore-35b-moe/amd_mi350x_eval.log | single | Idemcore 35B (MoE) | E4x128+1x2048 | AMD Instinct MI350X 288GB | 1 | - | 2560 |
| idemcore-27b/amd_mi350x_dec.log | single | Idemcore 27B | D32x64 | AMD Instinct MI350X 288GB | 1 | - | 2048 |
| idemcore-35b-moe/amd_mi350x_dec.log | single | Idemcore 35B (MoE) | D32x64 | AMD Instinct MI350X 288GB | 1 | - | 2048 |
| n1-v1.0-qwen3.8-27b/nvidia_h100.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA H100 80GB | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_h200.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA H200 141GB | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_a100.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA A100 80GB | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_rtx_pro_6000.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA RTX PRO 6000 Blackwell 96GB | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_rtx_5090.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA GeForce RTX 5090 32GB | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_b200.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA B200 180GB | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/nvidia_l40s.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | NVIDIA L40S 48GB | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/amd_mi350x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | AMD Instinct MI350X | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b/amd_mi300x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-424 | AMD Instinct MI300X | 1 | - | 424 |
| n1-v1.0-qwen3.8-27b-qual512/amd_mi350x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-qual512 | AMD Instinct MI350X | 1 | - | 4096 |
| n1-v1.0-qwen3.8-27b-qual512/amd_mi300x.log | single | Qwen3.8-27B (N1 v1.0) | n1-27b-qual512 | AMD Instinct MI300X | 1 | - | 4096 |
| ../evidence/google-tensor-2026-12-15/pixel6-oriole/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 6 CPU (Tensor G1) | 1 | - | 881 |
| ../evidence/google-tensor-2026-12-15/pixel7-panther/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 7 CPU (Tensor G2) | 1 | - | 881 |
| ../evidence/google-tensor-2026-12-15/pixel8pro-husky/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 8 Pro CPU (Tensor G3) | 1 | - | 881 |
| ../evidence/google-tensor-2026-12-15/pixel9-tokay/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Google Pixel 9 CPU (Tensor G4) | 1 | - | 881 |
| ../evidence/mediatek-mt6891z-2026-12-15/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Motorola edge 40 CPU (MediaTek MT6891Z) | 1 | - | 881 |
| ../evidence/samsung-exynos-2026-12-15/galaxy-a25-5g-sm-a256u1-a25x/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy A25 5G SM-A256U1 CPU (Exynos SoC, reported as s5e8825) | 1 | - | 881 |
| ../evidence/samsung-exynos-2026-12-15/galaxy-a54-5g-sm-a546u-a54x/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy A54 5G SM-A546U CPU (Exynos 1380) | 1 | - | 881 |
| ../evidence/samsung-exynos-2026-12-15/galaxy-a56-5g-sm-a566e-a56x/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy A56 5G SM-A566E CPU (Exynos 1580) | 1 | - | 881 |
| ../evidence/samsung-exynos-2026-12-15/galaxy-s23-fe-sm-s711n-r11s/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy S23 FE SM-S711N CPU (Exynos 2200) | 1 | - | 881 |
| ../evidence/samsung-exynos-2026-12-15/galaxy-s24-sm-s921n-e1s/result.v2.log | single | Qwen2.5-1.5B (N1) | q15_881 | Samsung Galaxy S24 SM-S921N CPU (Exynos SoC, reported as s5e9945) | 1 | - | 881 |

Workload `n1-27b-424`: a fixed test set of 8 payloads with 424 positions in total (payload `pi` 0–7), used for the Qwen3.8-27B logs of the N1 v1.0 engine. Each file in `n1-v1.0-qwen3.8-27b/` was captured on the GPU it is named for (measured 2026-12-04); all seven are byte-identical and have one `CHAIN`.

213 logs, 990779 rows. AMD Instinct MI350X logs measured 2026-11-22. N1 v1.0 logs measured 2026-12-04. The twelve rows whose path starts with `../evidence/` are the per-position format v2 logs of ten phones (four Google Pixel, five Samsung Galaxy with Exynos SoCs, one Motorola edge 40 with a MediaTek MT6891Z), measured 2026-12-14 to 2026-12-15, and of two AMD Radeon GPUs (see below); they are the files in the `evidence/` folders listed in the README (Qwen2.5-1.5B-Instruct N1, workload q15_881), each equal to the Galaxy Z Fold5 log.

Workload series `n1-chips-2026-12` (N1, measured 2026-12-11 to 2026-12-14): logs of Qwen2.5-1.5B and Qwen2.5-7B-Instruct from AWS Trainium (trn1), AWS Inferentia2 (inf2), NVIDIA A10G, L4 and L40S (AWS), Galaxy Z Fold5 and a Windows 11 ARM64 laptop (Snapdragon X Plus). Reference logs are in `x86-64-host-reference` (an x86-64 CPU run on the host) or named for the device. 41 logs and 26 pairs are added.

AMD Radeon (measured 2026-12-15): `../evidence/amd-radeon-2026-12-15/rx7900xtx/qwen2.5-1.5b/result.v2.log` and `../evidence/amd-radeon-2026-12-15/rx9070xt/qwen2.5-1.5b/result.v2.log` are the 881-position logs of Qwen2.5-1.5B (N1) on an AMD Radeon RX 7900 XTX (RDNA3) and an AMD Radeon RX 9070 XT (RDNA4), GPU; both are identical in their rows to the Galaxy Z Fold5 log. 2 logs and 2 pairs are added; the samples now have 213 logs and 201 pairs in total.
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e/G64.B1.log | single | Qwen2.5-1.5B (N1) | G64.B1 | Google Cloud TPU v5e | 1 | - | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e/G64.B8.log | single | Qwen2.5-1.5B (N1) | G64.B8 | Google Cloud TPU v5e | 1 | - | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e/G64.B16.log | single | Qwen2.5-1.5B (N1) | G64.B16 | Google Cloud TPU v5e | 1 | - | 881 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/G16.B8.log | single | Qwen2.5-7B-Instruct (N1) | G16.B8 | Google Cloud TPU v5e | 1 | - | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/G16.B32.log | single | Qwen2.5-7B-Instruct (N1) | G16.B32 | Google Cloud TPU v5e | 1 | - | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/T.B8.log | single | Qwen2.5-7B-Instruct (N1) | T.B8 | Google Cloud TPU v5e | 1 | - | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e/T.B32.log | single | Qwen2.5-7B-Instruct (N1) | T.B32 | Google Cloud TPU v5e | 1 | - | 107 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/G64.B1.log | single | Qwen2.5-1.5B (N1) | G64.B1 | Google Cloud TPU v6e | 1 | - | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/G64.B8.log | single | Qwen2.5-1.5B (N1) | G64.B8 | Google Cloud TPU v6e | 1 | - | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/G64.B16.log | single | Qwen2.5-1.5B (N1) | G64.B16 | Google Cloud TPU v6e | 1 | - | 881 |
| n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e/G64.B64.log | single | Qwen2.5-1.5B (N1) | G64.B64 | Google Cloud TPU v6e | 1 | - | 881 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/G16.B8.log | single | Qwen2.5-7B-Instruct (N1) | G16.B8 | Google Cloud TPU v6e | 1 | - | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/G16.B32.log | single | Qwen2.5-7B-Instruct (N1) | G16.B32 | Google Cloud TPU v6e | 1 | - | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/G16.B64.log | single | Qwen2.5-7B-Instruct (N1) | G16.B64 | Google Cloud TPU v6e | 1 | - | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/G16.B128.log | single | Qwen2.5-7B-Instruct (N1) | G16.B128 | Google Cloud TPU v6e | 1 | - | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/G16.B256.log | single | Qwen2.5-7B-Instruct (N1) | G16.B256 | Google Cloud TPU v6e | 1 | - | 155 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/T.B8.log | single | Qwen2.5-7B-Instruct (N1) | T.B8 | Google Cloud TPU v6e | 1 | - | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/T.B32.log | single | Qwen2.5-7B-Instruct (N1) | T.B32 | Google Cloud TPU v6e | 1 | - | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/T.B64.log | single | Qwen2.5-7B-Instruct (N1) | T.B64 | Google Cloud TPU v6e | 1 | - | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/T.B128.log | single | Qwen2.5-7B-Instruct (N1) | T.B128 | Google Cloud TPU v6e | 1 | - | 107 |
| n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e/T.B256.log | single | Qwen2.5-7B-Instruct (N1) | T.B256 | Google Cloud TPU v6e | 1 | - | 107 |
| n1-chips-2026-12/qwen2.5-7b/x86-64-host-reference/setA_hostref_cpu.G16.B8.log | single | Qwen2.5-7B-Instruct (N1) | G16.B8 | x86-64 CPU (host reference run) | 1 | - | 155 |
