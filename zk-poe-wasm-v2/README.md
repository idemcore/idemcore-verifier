# Idemcore Unified Zero-GPU WebAssembly Verifier (v4.0.0)

Standalone zero-import WebAssembly verifier (`idemcore_zk_poe_m5_wasm.wasm`, 825,137 B, SHA-256 `6edae6294402c588b605bb4de83bcdc24111c1117198fc818236bd8f6e6a3006`) covering all 12 Idemcore verification peaks across Layers 2, 4, 5, and 6. Runs offline in Node.js or any modern browser with zero GPU and zero external runtime imports.

## Supported Modes (`verify_m55_wasm.mjs` & `idemcore-verify zk-poe --mode`)

| Mode | WASM Export | Policy Magic | Layer / Peak |
|---|---|---|---|
| `single` | `verify_m55_single_pinned` | `IDEMPOL1` | Layer-4 ZK-PoE v1/v2/v3 single-step (MoE & Dense) |
| `batched` | `verify_m55_batched_pinned` | `IDEMPOL1` | Layer-4 ZK-PoE v1/v2/v3 multi-step batched |
| `v2-exec` | `verify_v2_execution_pinned` | `IDZKV2P1` | Layer-4 ZK-PoE v2 Private MoE Routing + Paged KV |
| `v3-zero-leak` | `verify_v3_zero_leak_pinned` | `IDEMV3PL` | Layer-4 ZK-PoE v3 Zero-Leak 48L single |
| `v3-zero-leak-batched` | `verify_v3_zero_leak_batched_pinned` | `IDEMV3PL` | Layer-4 ZK-PoE v3 Zero-Leak 48L batched |
| `zk-agent` | `verify_zk_agent_trajectory` | `ZAGP` v1 | Layer-5 ZK-Agent (`ZAGT` v1) |
| `zk-recursive` | `verify_zk_recursive_o1` | `IDEMZREP` | Peak #6 Recursive IVC O(1) (`IDEMZREC`) |
| `zk-kvcache-o1` | `verify_zk_kvcache_o1` | `IDEMZKVP` v2 | Peak #10 v2 ZK-KV-Cache O(1) 310/310 tensors (`IDEMZKV1` v2) |
| `zk-pot` | `verify_zk_pot_training` | `IDEMZPOP` | Layer-2 ZK-PoT Training (`IDEMZPOT`) |
| `zk-compliance` | `verify_zk_compliance_cert` | `IDEMZUNP` v1 | Peak #7 v1 ZK-Compliance (`IDEMZUNC` v1) |
| `zk-compliance-28l` | `verify_zk_compliance_28l_cert` | `IDEMZUNP` v2 | Peak #7 v2 ZK-Compliance 28/28L (`IDEMZUNC` v2) |
| `zk-private-weights` | `verify_zk_private_weights_receipt` | `ZPRP` v4 | Peak #11 v4 ZK-PrivateWeights Zero-Gap 310/310 (`ZPRW` v4) |
| `zk-multimodal` | `verify_zk_multimodal_chain` | `ZMUP` v1–v3 | Peak #8 v2 ZK-Multimodal 27/27 ViT + 48/48 MoE (`ZMUL` v3) |
| `zk-video-control` | `verify_zk_video_control_chain` | `ZMVP` v1 | Peak #12 ZK-Video+Control 4-frame + 6 safety gates (`ZMVC` v1) |

## Quick Self-Verification

```bash
cd zk-poe-wasm-v2
sha256sum -c SHA256SUMS
node verify_m55_wasm.mjs zk-agent vectors-v3/banking_4step.zagt vectors-v3/banking_policy.zagp ./idemcore_zk_poe_m5_wasm.wasm 1
node verify_m55_wasm.mjs zk-recursive vectors-v4/ivc_n1024_128bit_zrec.bin vectors-v4/ivc_n1024_128bit_zrep.bin ./idemcore_zk_poe_m5_wasm.wasm 1
```

Large stock-model proof bundles (including Peak #11 v4 `zprw_v4_101bit.bin` 27.4 MB and `zprw_v4_128bit.bin` 35.5 MB, 0-bit identical across NVIDIA H100 and AMD Instinct MI300X) are published as GitHub Release `v4.0.0` assets with `RELEASE_v4.0.0_SHA256SUMS.txt`.
