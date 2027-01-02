# Idemcore Unified Zero-GPU WebAssembly Verifier App (v5.0.1)

Standalone zero-import WebAssembly verifier suite (**2.8 MiB total**, under 5 MB) covering **all 16 Idemcore verification peaks** across Layers 2, 4, 5, and 6. Runs offline in Node.js or any modern browser with zero GPU, zero external runtime imports, zero model weights, and zero cleartext prompts.

## WASM Modules (< 5 MB Total)

| Module | Size (B) | SHA-256 | Coverage |
|---|---:|---|---|
| `idemcore_zk_poe_m5_wasm.wasm` | 825,260 | `6edae6294402c588b605bb4de83bcdc24111c1117198fc818236bd8f6e6a3006` | Peaks #1–#12 (Layers 2, 4, 5, 6) |
| `idemcore_zk_dual_blind_v2_wasm.wasm` | 811,215 | `68c270ea345245015df600e69010e100453747e6ebdbdecf1950de3a49ff24fc` | Peak #13 (`ZDBW v1`) & Peak #16 (`ZDBW v2`) |
| `idemcore_zk_distributed_wasm.wasm` | 651,747 | `b1143700ba306e7aa465ef94e5ed16abc0fb63c12736e80063a568135aa0eb94` | Peak #14 (`ZDIST v1`, 3-GPU 687/687 tensors) |
| `idemcore_zk_rl_grpo_wasm.wasm` | 541,053 | `aa76a706c7e2fdcbe9dbffed337201549dbaeff7bccb9162ca13906186baa1d8` | Peak #15 (`ZRLG v1`, 28/28L `o_proj` LoRA r=32) |

## Supported Modes (`verify_m55_wasm.mjs` & `idemcore-verify zk-poe --mode`)

| Mode | WASM Export | Policy Magic | Layer / Peak | Scope |
|---|---|---|---|---|
| `single` | `verify_m55_single_pinned` | `IDEMPOL1` | Layer-4 ZK-PoE v1/v2/v3 single-step | MoE & Dense |
| `batched` | `verify_m55_batched_pinned` | `IDEMPOL1` | Layer-4 ZK-PoE v1/v2/v3 multi-step batched | MoE & Dense |
| `v2-exec` | `verify_v2_execution_pinned` | `IDZKV2P1` | Layer-4 ZK-PoE v2 Private MoE + Paged KV | Full 48L MoE |
| `v3-zero-leak` | `verify_v3_zero_leak_pinned` | `IDEMV3PL` | Layer-4 ZK-PoE v3 Zero-Leak 48L single | Full 48L MoE |
| `v3-zero-leak-batched` | `verify_v3_zero_leak_batched_pinned` | `IDEMV3PL` | Layer-4 ZK-PoE v3 Zero-Leak 48L batched | Full 48L MoE |
| `zk-agent` | `verify_zk_agent_trajectory` | `ZAGP` v1 | Layer-5 ZK-Agent (`ZAGT` v1) | Enterprise trajectory |
| `zk-recursive` | `verify_zk_recursive_o1` | `IDEMZREP` | Peak #6 Recursive IVC O(1) (`IDEMZREC`) | Constant-size IVC |
| `zk-kvcache-o1` | `verify_zk_kvcache_o1` | `IDEMZKVP` v2 | Peak #10 v2 ZK-KV-Cache O(1) (`IDEMZKV1` v2) | Full model (310/310 tensors) |
| `zk-pot` | `verify_zk_pot_training` | `IDEMZPOP` | Layer-2 ZK-PoT Training (`IDEMZPOT`) | Per-layer LoRA |
| `zk-compliance` | `verify_zk_compliance_cert` | `IDEMZUNP` v1 | Peak #7 v1 ZK-Compliance (`IDEMZUNC` v1) | Per-layer LoRA |
| `zk-compliance-28l` | `verify_zk_compliance_28l_cert` | `IDEMZUNP` v2 | Peak #7 v2 ZK-Compliance 28/28L (`IDEMZUNC` v2) | 28/28L `self_attn.o_proj` (2048x2048) + LoRA r=32 |
| `zk-private-weights` | `verify_zk_private_weights_receipt` | `ZPRP` v4 | Peak #11 v4 ZK-PrivateWeights (`ZPRW` v4) | Full model (310/310 tensors) |
| `zk-multimodal` | `verify_zk_multimodal_chain` | `ZMUP` v1–v3 | Peak #8 v2 ZK-Multimodal (`ZMUL` v3) | 27/27 ViT + 48/48 MoE |
| `zk-video-control` | `verify_zk_video_control_chain` | `ZMVP` v1 | Peak #12 ZK-Video+Control (`ZMVC` v1) | 4-frame + 6 safety gates |
| `zk-dual-blind` | `verify_zk_dual_blind_bundle` | `ZDBP` v1 | Peak #13 ZK-DualBlind v1 (`ZDBW` v1) | Full model (310/310 tensors, T=1) |
| `zk-distributed` | `verify_zk_distributed_receipt` | `ZDSP` v1 | Peak #14 ZK-Distributed (`ZDIST` v1) | Full model (36/36L, 687/687 tensors, 3-GPU) |
| `zk-rl-grpo` | `verify_zk_rl_grpo_cert` | `IDEMZRLP` v1 | Peak #15 ZK-RL/GRPO (`ZRLG` v1) | 28/28L `self_attn.o_proj` (2048x2048) + LoRA r=32, G=4 |
| `zk-dual-blind-v2` | `verify_zk_dual_blind_v2_bundle` | `ZDBP` v2 | Peak #16 ZK-DualBlind v2 (`ZDBW` v2) | Full model (310/310 tensors, T=64..512) |
