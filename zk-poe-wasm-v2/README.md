# idemcore-verifier v2.1.0 (Apache-2.0 — Standalone Zero-GPU WASM Verifier + Lean 4 Formal Spec)

Standalone, zero-dependency WebAssembly (`wasm32-unknown-unknown`) verifier and verified Layer-4 **Idemcore-ZK-PoE** proof bundles for unmodified official stock **`Qwen/Qwen3-30B-A3B`** (Hugging Face revision `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`, 48 layers, `30.5B` total / `3.3B` active MoE parameters, zero weight modification).

Companion specifications:
- Internet-Draft `draft-wick-ai-zk-execution-proof-01` (Layer 4 of the Idemcore verifiable AI trust stack; supersedes `-00` while preserving full backward compatibility)
- Lean 4 machine-checked verifier soundness proofs in `../lean-verifier/` (**11 theorems**, `0 sorry`, `0` custom axioms)

## What is new in v2.1.0 (Strictly Additive)

- **`V2Soundness100Bit` profile (`Q=50, pow_bits=26`):** raises proven Johnson soundness from `63.5-bit` (v1 / `v2.0.0`) to **`101.0-bit` proven Johnson** / **`176.0-bit` conjectured**.
- **Backward-compatible `310.5 KiB` WASM binary (`317,909 B`):** verifies both `v2.0.0` (`vectors/`) and `v2.1.0` (`vectors-v2/`) proof bundles in Node.js and real Chromium WebAssembly (`77.6 ms` single, `294.3 ms` 8-step batched, `6.7 ms` unified private-routing execution proof).
- **Zero-public-index Private MoE Routing + Active-Only Opening + 32,768-token Paged KV Merkle:** exported via `verify_v2_execution_pinned` with `IDZKV2P1` caller-pinned `TrustedPolicy`.
- **0-bit exact cross-silicon proof identity:** verified byte-for-byte identical between AWS NVIDIA H100 (`<= 12 GiB` cap) and AMD Instinct MI300X (non-commercial academic R&D; commercial Idemcore workloads run exclusively on AWS EC2), plus 3-vendor `Intel Xeon == NVIDIA H100 == AMD MI300X` 0-bit parity on Private MoE Routing and `V2ExecutionProof`.

## Contents (Strictly Verifier-Only)

- `idemcore_zk_poe_m5_wasm.wasm` — Standalone zero-import WASM verifier (`317,909 B` = `310.5 KiB`)
- `verify_m55_wasm.mjs` — Node.js CLI verification & tamper-rejection harness (`single`, `batched`, `v2-exec`)
- `index.html` — Standalone static Live Browser Verifier (zero backend, zero external CDN)
- `vectors/` — Unchanged `v2.0.0` (63.5-bit Johnson) stock `Qwen3-30B-A3B` proof vectors (backward-compatible)
- `vectors-v2/` — `v2.1.0` (`101.0-bit` proven Johnson) proof vectors and caller-pinned policies:
  - `v2_single_qwen3_stock_bundle.bin` (`3,356,937 B` = `3.201 MiB`, 48L stock `Qwen3-30B-A3B`, **0-bit identical** H100 == MI300X)
  - `v2_single_qwen3_stock_policy.bin` (`112 B`, `IDEMPOL1`, `Q=50, pow_bits=26`)
  - `v2_batched_qwen3_stock_policy.bin` (`124 B`, `IDEMPOL1`, `Q=50, pow_bits=26`) — paired with `v2_batched_qwen3_stock_bundle.bin` (`7,999,296 B` = `7.629 MiB`, attached to GitHub Release `v2.1.0`)
  - `v2_private_exec_bundle.bin` (`257,208 B` = `251.2 KiB`, unified `V2ExecutionProof` with 0 public expert indices, **0-bit identical** Xeon == H100 == MI300X)
  - `v2_private_exec_policy.bin` (`162 B`, `IDZKV2P1`)
- `SHA256SUMS` — SHA-256 digests for all staged files and the `v2.1.0` release asset

## Quick Self-Verification (Zero GPU)

```bash
# 1. Verify v2 101-bit single-token 48-layer stock Qwen3-30B-A3B proof
node zk-poe-wasm-v2/verify_m55_wasm.mjs single \
  zk-poe-wasm-v2/vectors-v2/v2_single_qwen3_stock_bundle.bin \
  zk-poe-wasm-v2/vectors-v2/v2_single_qwen3_stock_policy.bin

# 2. Verify v2 unified Private MoE Routing + Active-Only + Paged KV proof
node zk-poe-wasm-v2/verify_m55_wasm.mjs v2-exec \
  zk-poe-wasm-v2/vectors-v2/v2_private_exec_bundle.bin \
  zk-poe-wasm-v2/vectors-v2/v2_private_exec_policy.bin

# 3. Verify v1 (v2.0.0) backward compatibility
node zk-poe-wasm-v2/verify_m55_wasm.mjs single \
  zk-poe-wasm-v2/vectors/single_qwen3_stock_bundle.bin \
  zk-poe-wasm-v2/vectors/single_qwen3_stock_policy.bin
```

## Honest Scope & Boundaries

- Full 48-layer stock `Qwen3-30B-A3B` bundles (`v2_single` and `v2_batched`) currently use position-first commitment while zero-public-expert-index Private MoE Routing + Active-Only opening + 32,768-token Paged KV are proven end-to-end with 3-vendor 0-bit parity in `V2ExecutionProof`.
- Crossing `< 1.0 s/step` on 48 layers awaits GPU-resident sumcheck execution.
- Prover internals are proprietary and are not included in this repository.

## License

Apache License 2.0 (see `LICENSE`).
