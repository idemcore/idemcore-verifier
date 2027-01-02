# Layer & Tensor Scope Alignment Reference (v5.0.1)

Every Idemcore preprint, IETF Internet-Draft, and verifier release strictly distinguishes **full-model tensor scope** from **per-layer LoRA/projection scope** across Abstract, tables, and experimental sections.

## 1. Full-Model Tensor Scope

| Peak / Paper | Wire Format | Unmodified Stock Model | Exact Proved Scope | Cross-Silicon Parity |
|---|---|---|---|---|
| **Peak #10** (KV-Cache O(1)) | `IDEMZKV1 v2 / IDEMZKVP v2` | `Qwen/Qwen3-1.7B` | **Full model, 310/310 tensors** (embedding, all 28 layers, final RMSNorm, tied lm_head) | 0-bit exact (H100 == MI300X) |
| **Peak #11 / Paper #9** (PrivateWeights) | `ZPRW v4 / ZPRP v4` | `Qwen/Qwen3-1.7B` | **Full model, 310/310 tensors** (`zero_weight_leak = true`) | 0-bit exact (H100 == MI300X) |
| **Peak #13 & #16 / Paper #10** (DualBlind v1 & v2) | `ZDBW v1/v2 / ZDBP v1/v2` | `Qwen/Qwen3-1.7B` | **Full model, 310/310 tensors** (`T=1, 64, 128, 256, 512`, `zero_weight_leak = true` [847 probes], `zero_io_leak = true`) | 0-bit exact (H100 == MI300X) |
| **Peak #14 / Paper #11** (Distributed Multi-GPU) | `ZDIST v1 / ZDSP v1` | `openai/gpt-oss-120b` (116.8B total / ~5.1B active MoE params, 128 experts top-4) | **Full model, 36/36 layers, 687/687 tensors** across 3 heterogeneous GPUs (H100 → L40S → MI300X) | 0-bit exact (3-GPU == single-GPU MI300X, 4/4 files) |

*Timing note (Peaks #13 & #16):* All `T=1..512` runs executed on shared GPUs alongside active background serving daemons (H100 12 GiB allocation-cap refusals; MI300X OOM CPU fallback on large openings), proving real-world resilience; isolated dedicated GPUs yield lower proving latency.

## 2. Per-Layer LoRA / Projection Scope (Never Claimed as Full-Model)

| Peak / Paper | Wire Format | Unmodified Stock Model | Exact Proved Scope | Cross-Silicon Parity |
|---|---|---|---|---|
| **Peak #7 v2 / Paper #7** (ZK-Compliance) | `IDEMZUNC v2 / IDEMZUNP v2` | `Qwen/Qwen3-1.7B` | **28/28 layers `self_attn.o_proj` (2048×2048) + LoRA rank-32** (non-membership & unlearning certificate) | 0-bit exact (H100 == MI300X) |
| **Peak #15 / Paper #12** (ZK-RL / GRPO) | `ZRLG v1 / IDEMZRLP v1` | `Qwen/Qwen3-1.7B` | **28/28 layers `self_attn.o_proj` (2048×2048) + LoRA rank-32, `G=4` group rollouts** (112 layer-forward passes + reward/advantage/clipping/KL update) | 0-bit exact (H100 == MI300X, 4/4 files) |

## Published Zenodo Preprints #10–#12

- [Paper #10 v1.0 · Idemcore-ZK-DualBlind](https://zenodo.org/records/25890419) — DOI [10.5281/zenodo.25890419](https://doi.org/10.5281/zenodo.25890419). Unmodified stock Qwen/Qwen3-1.7B, full model, 310/310 tensors (ZDBW v1/v2, T=1, 64, 128, 256, 512); 40 Lean 4 theorems.
- [Paper #11 v1.0 · Idemcore-ZK-Distributed](https://zenodo.org/records/25890442) — DOI [10.5281/zenodo.25890442](https://doi.org/10.5281/zenodo.25890442). Unmodified stock openai/gpt-oss-120b (116.8B total / ~5.1B active MoE parameters; 128 experts, top-4), full model, 36/36 layers, 687/687 tensors (ZDIST v1); 19 Lean 4 theorems.
- [Paper #12 v1.0 · Idemcore-ZK-RL](https://zenodo.org/records/25890465) — DOI [10.5281/zenodo.25890465](https://doi.org/10.5281/zenodo.25890465). Unmodified stock Qwen/Qwen3-1.7B, per-layer scope only: 28/28 layers self_attn.o_proj (2048x2048) + LoRA rank-32, G=4 rollouts (ZRLG v1); not a full-model proof; 16 Lean 4 theorems.
